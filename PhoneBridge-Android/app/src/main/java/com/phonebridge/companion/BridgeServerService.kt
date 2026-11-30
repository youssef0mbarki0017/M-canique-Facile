package com.phonebridge.companion
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.os.Build
import android.os.IBinder
import java.io.BufferedInputStream
import java.io.BufferedOutputStream
import java.io.File
import java.net.InetSocketAddress
import java.net.ServerSocket
import java.net.URI
import java.net.URLDecoder
import java.util.concurrent.atomic.AtomicBoolean

class BridgeServerService : Service() {
    companion object {
        const val ACTION_START = "com.phonebridge.START"
        const val ACTION_STOP = "com.phonebridge.STOP"
        const val ACTION_STATE = "com.phonebridge.STATE"
        const val EXTRA_RUNNING = "running"
        private const val CHANNEL = "phonebridge_connection"
        private const val PORT = 8765
        private const val MAX_UPLOAD_BYTES = 200L * 1024 * 1024
    }
    private val alive = AtomicBoolean(false)
    @Volatile private var server: ServerSocket? = null
    @Volatile private var token: String = ""
    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_STOP -> { stopServer(); stopSelf(); return START_NOT_STICKY }
            ACTION_START -> {
                token = intent.getStringExtra("pair_code") ?: ""
                if (!token.matches(Regex("\\d{6}"))) {
                    publishState(false); stopSelf(); return START_NOT_STICKY
                }
                createChannel()
                startForeground(41, notification("Starting local connection"))
                if (alive.compareAndSet(false, true)) Thread({ serve() }, "PhoneBridge-HTTP").start()
            }
        }
        return START_NOT_STICKY
    }

    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= 26) getSystemService(NotificationManager::class.java)
            .createNotificationChannel(NotificationChannel(CHANNEL, "PhoneBridge connection", NotificationManager.IMPORTANCE_LOW))
    }

    private fun notification(message: String): Notification {
        val builder = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, CHANNEL) else Notification.Builder(this)
        return builder.setContentTitle("PhoneBridge").setContentText(message)
            .setSmallIcon(android.R.drawable.stat_sys_data_bluetooth).setOngoing(true).build()
    }

    private fun publishState(running: Boolean) {
        getSharedPreferences("phonebridge", MODE_PRIVATE).edit().putBoolean("server_running", running).apply()
        sendBroadcast(Intent(ACTION_STATE).setPackage(packageName).putExtra(EXTRA_RUNNING, running))
    }

    private fun serve() {
        try {
            ServerSocket().use { socket ->
                socket.reuseAddress = true
                socket.bind(InetSocketAddress(PORT))
                server = socket
                publishState(true)
                getSystemService(NotificationManager::class.java).notify(41, notification("PhoneBridge listening on port $PORT"))
                while (alive.get()) {
                    try { Thread({ handle(socket.accept()) }, "PhoneBridge-client").start() }
                    catch (e: Exception) { if (alive.get()) throw e }
                }
            }
        } catch (_: Exception) {
            if (alive.get()) { alive.set(false); publishState(false); stopSelf() }
        } finally { server = null; publishState(false) }
    }

    private fun handle(client: java.net.Socket) {
        client.use { connection ->
            try {
                connection.soTimeout = 30000
                val input = BufferedInputStream(connection.getInputStream())
                val output = BufferedOutputStream(connection.getOutputStream())
                val headerBytes = ArrayList<Byte>()
                var matched = 0
                while (headerBytes.size < 16384 && matched < 4) {
                    val b = input.read()
                    if (b < 0) return
                    headerBytes.add(b.toByte())
                    matched = when {
                        matched == 0 && b == 13 -> 1
                        matched == 1 && b == 10 -> 2
                        matched == 2 && b == 13 -> 3
                        matched == 3 && b == 10 -> 4
                        b == 13 -> 1
                        else -> 0
                    }
                }
                if (matched != 4) { respond(output, 400, "Bad Request", "Malformed headers"); return }
                val lines = headerBytes.toByteArray().toString(Charsets.ISO_8859_1).split("\r\n")
                val first = lines.firstOrNull()?.split(" ") ?: return
                if (first.size < 2) return
                val method = first[0]
                val target = first[1]
                val headers = lines.drop(1).mapNotNull {
                    val index = it.indexOf(':')
                    if (index > 0) it.substring(0, index).trim().lowercase() to it.substring(index + 1).trim() else null
                }.toMap()
                if (token.length != 6 || headers["authorization"] != "Bearer $token") {
                    respond(output, 401, "Unauthorized", "Pair code required"); return
                }
                val uri = try { URI(target) } catch (_: Exception) {
                    respond(output, 400, "Bad Request", "Invalid request target"); return
                }
                when {
                    method == "GET" && uri.path == "/status" ->
                        respond(output, 200, "OK", """{"app":"PhoneBridge","version":"1.0.1","status":"ready"}""", "application/json")
                    method == "POST" && uri.path == "/upload" -> {
                        val query = uri.rawQuery.orEmpty().split("&").mapNotNull { item ->
                            val pair = item.split("=", limit = 2)
                            if (pair.size == 2) URLDecoder.decode(pair[0], "UTF-8") to URLDecoder.decode(pair[1], "UTF-8") else null
                        }.toMap()
                        val safeName = File(query["name"] ?: "phonebridge-file.bin").name
                            .replace(Regex("[^A-Za-z0-9._-]"), "_").take(120).ifBlank { "received.bin" }
                        val length = headers["content-length"]?.toLongOrNull()
                        if (length == null || length < 0 || length > MAX_UPLOAD_BYTES) {
                            respond(output, 400, "Bad Request", "Valid Content-Length up to 200 MB required"); return
                        }
                        val base = getExternalFilesDir(null)
                        if (base == null) { respond(output, 500, "Storage Error", "App storage unavailable"); return }
                        val folder = File(base, "Received")
                        if (!folder.exists() && !folder.mkdirs()) {
                            respond(output, 500, "Storage Error", "Could not create received-files folder"); return
                        }
                        var destination = File(folder, safeName)
                        var suffix = 1
                        val stem = destination.nameWithoutExtension
                        val extension = destination.extension.let { if (it.isBlank()) "" else ".$it" }
                        while (destination.exists()) { destination = File(folder, "$stem ($suffix)$extension"); suffix++ }
                        val temporary = File.createTempFile("upload-", ".part", folder)
                        try {
                            temporary.outputStream().buffered().use { out ->
                                val buffer = ByteArray(8192)
                                var remaining = length
                                while (remaining > 0) {
                                    val count = input.read(buffer, 0, minOf(buffer.size.toLong(), remaining).toInt())
                                    if (count < 0) throw IllegalStateException("Upload ended early")
                                    out.write(buffer, 0, count); remaining -= count
                                }
                            }
                            if (!temporary.renameTo(destination)) throw IllegalStateException("Could not save uploaded file")
                        } finally { if (temporary.exists()) temporary.delete() }
                        respond(output, 200, "OK", """{"saved":"${destination.name}","bytes":$length}""", "application/json")
                    }
                    else -> respond(output, 404, "Not Found", "Unknown endpoint")
                }
            } catch (_: Exception) { }
        }
    }

    private fun respond(out: BufferedOutputStream, code: Int, status: String, body: String, type: String = "text/plain; charset=utf-8") {
        val bytes = body.toByteArray(Charsets.UTF_8)
        val header = "HTTP/1.1 $code $status\r\nContent-Type: $type\r\nContent-Length: ${bytes.size}\r\nConnection: close\r\n\r\n"
        out.write(header.toByteArray(Charsets.UTF_8)); out.write(bytes); out.flush()
    }

    private fun stopServer() {
        alive.set(false)
        try { server?.close() } catch (_: Exception) { }
        server = null
        publishState(false)
        if (Build.VERSION.SDK_INT >= 24) stopForeground(STOP_FOREGROUND_REMOVE) else @Suppress("DEPRECATION") stopForeground(true)
    }
    override fun onDestroy() { stopServer(); super.onDestroy() }
}