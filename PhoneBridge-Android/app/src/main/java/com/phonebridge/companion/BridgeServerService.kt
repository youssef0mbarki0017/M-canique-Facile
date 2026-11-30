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
import java.net.ServerSocket
import java.net.URLDecoder
import java.util.concurrent.atomic.AtomicBoolean

class BridgeServerService : Service() {
    companion object {
        const val ACTION_START = "com.phonebridge.START"
        const val ACTION_STOP = "com.phonebridge.STOP"
        private const val CHANNEL = "phonebridge_connection"
        private const val PORT = 8765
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
                createChannel()
                startForeground(41, notification("Waiting for PhoneBridge PC"))
                if (alive.compareAndSet(false, true)) Thread({ serve() }, "PhoneBridge-HTTP").start()
            }
        }
        return START_STICKY
    }

    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            getSystemService(NotificationManager::class.java).createNotificationChannel(
                NotificationChannel(CHANNEL, "PhoneBridge connection", NotificationManager.IMPORTANCE_LOW)
            )
        }
    }

    private fun notification(message: String): Notification {
        val builder = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, CHANNEL) else Notification.Builder(this)
        return builder.setContentTitle("PhoneBridge").setContentText(message)
            .setSmallIcon(android.R.drawable.stat_sys_data_bluetooth).setOngoing(true).build()
    }

    private fun serve() {
        try {
            ServerSocket(PORT).use { socket ->
                server = socket
                while (alive.get()) {
                    try {
                        val client = socket.accept()
                        Thread({ handle(client) }, "PhoneBridge-client").start()
                    } catch (_: Exception) {
                        if (alive.get()) continue
                    }
                }
            }
        } catch (_: Exception) {
            alive.set(false)
            stopSelf()
        }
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
                val headerText = headerBytes.toByteArray().toString(Charsets.ISO_8859_1)
                val lines = headerText.split("\r\n")
                val first = lines.firstOrNull()?.split(" ") ?: return
                if (first.size < 2) return
                val method = first[0]
                val target = first[1]
                val headers = lines.drop(1).mapNotNull {
                    val index = it.indexOf(':')
                    if (index > 0) it.substring(0, index).trim().lowercase() to it.substring(index + 1).trim() else null
                }.toMap()
                if (headers["authorization"] != "Bearer $token" || token.length != 6) {
                    respond(output, 401, "Unauthorized", "Pair code required")
                    return
                }
                when {
                    method == "GET" && target == "/status" ->
                        respond(output, 200, "OK", """{"app":"PhoneBridge","version":"1.0.0","status":"ready"}""", "application/json")
                    method == "POST" && target.startsWith("/upload") -> {
                        val nameParam = target.substringAfter("name=", "phonebridge-file.bin").substringBefore('&')
                        val name = File(URLDecoder.decode(nameParam, "UTF-8")).name
                            .replace(Regex("[^A-Za-z0-9._-]"), "_").take(120).ifBlank { "received.bin" }
                        val length = headers["content-length"]?.toLongOrNull()
                        if (length == null || length < 0 || length > 200L * 1024 * 1024) {
                            respond(output, 400, "Bad Request", "Valid Content-Length up to 200 MB required")
                            return
                        }
                        val folder = File(getExternalFilesDir(null), "Received").apply { mkdirs() }
                        val destination = File(folder, name)
                        destination.outputStream().buffered().use { fileOut ->
                            val buffer = ByteArray(8192)
                            var remaining = length
                            while (remaining > 0) {
                                val count = input.read(buffer, 0, minOf(buffer.size.toLong(), remaining).toInt())
                                if (count < 0) throw IllegalStateException("Upload ended early")
                                fileOut.write(buffer, 0, count)
                                remaining -= count
                            }
                        }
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
        if (Build.VERSION.SDK_INT >= 24) stopForeground(STOP_FOREGROUND_REMOVE) else @Suppress("DEPRECATION") stopForeground(true)
    }

    override fun onDestroy() { stopServer(); super.onDestroy() }
}
