package com.phonebridge.companion

import android.Manifest
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import java.net.NetworkInterface
import java.util.Collections
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat

private val Bg = Color(0xFF0A0F1E)
private val Panel = Color(0xFF121A2E)
private val Cyan = Color(0xFF00E5FF)
private val Green = Color(0xFF22C55E)
private val Muted = Color(0xFF9AA9C2)

class MainActivity : ComponentActivity() {
    private val serverRunning = mutableStateOf(false)
    private var receiverRegistered = false
    private val stateReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            serverRunning.value = intent?.getBooleanExtra(BridgeServerService.EXTRA_RUNNING, false) ?: false
        }
    }

    private val notificationPermission = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prefs = getSharedPreferences("phonebridge", MODE_PRIVATE)
        val pairCode = prefs.getString("pair_code", null) ?: (100000..999999).random().toString()
            .also { prefs.edit().putString("pair_code", it).apply() }
        serverRunning.value = prefs.getBoolean("server_running", false)

        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            notificationPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
        }

        setContent {
            val running by serverRunning
            var address by remember { mutableStateOf(findIpv4Address()) }
            MaterialTheme(colorScheme = darkColorScheme(
                primary = Cyan, background = Bg, surface = Panel,
                onPrimary = Bg, onBackground = Color.White, onSurface = Color.White
            )) {
                Surface(Modifier.fillMaxSize(), color = Bg) {
                    Column(
                        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(22.dp),
                        verticalArrangement = Arrangement.spacedBy(16.dp)
                    ) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Box(Modifier.size(48.dp).background(Cyan, RoundedCornerShape(14.dp)), contentAlignment = Alignment.Center) {
                                Text("PB", color = Bg, fontWeight = FontWeight.Black, fontSize = 18.sp)
                            }
                            Spacer(Modifier.width(12.dp))
                            Column {
                                Text("PhoneBridge", fontSize = 25.sp, fontWeight = FontWeight.Bold, color = Color.White)
                                Text("Your phone, connected.", color = Muted, fontSize = 13.sp)
                            }
                        }
                        Card(colors = CardDefaults.cardColors(containerColor = Panel), shape = RoundedCornerShape(20.dp)) {
                            Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                                Text("CONNECTION STATUS", color = Muted, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Box(Modifier.size(10.dp).background(if (running) Green else Muted, RoundedCornerShape(50)))
                                    Spacer(Modifier.width(8.dp))
                                    Text(if (running) "Local server running" else "Server stopped", color = Color.White, fontWeight = FontWeight.SemiBold)
                                }
                                Text("Local companion server • Port 8765", color = Muted, fontSize = 12.sp)
                                Button(
                                    onClick = {
                                        val action = if (running) BridgeServerService.ACTION_STOP else BridgeServerService.ACTION_START
                                        val serviceIntent = Intent(this@MainActivity, BridgeServerService::class.java)
                                            .setAction(action).putExtra("pair_code", pairCode)
                                        if (Build.VERSION.SDK_INT >= 26 && !running) startForegroundService(serviceIntent) else startService(serviceIntent)
                                        address = findIpv4Address()
                                    },
                                    modifier = Modifier.fillMaxWidth(),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = if (running) Color(0xFF334155) else Cyan,
                                        contentColor = if (running) Color.White else Bg
                                    )
                                ) { Text(if (running) "Stop PhoneBridge" else "Start PhoneBridge", fontWeight = FontWeight.Bold) }
                            }
                        }
                        Card(colors = CardDefaults.cardColors(containerColor = Panel), shape = RoundedCornerShape(20.dp)) {
                            Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                                Text("PAIR YOUR PC", color = Muted, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                                Text("1. Connect both devices to the same trusted Wi-Fi.", color = Color.White, fontSize = 14.sp)
                                Text("2. Start PhoneBridge. Use the IP, port and pair code in a compatible PC client.", color = Color.White, fontSize = 14.sp)
                                InfoLine("PHONE IP", address ?: "No Wi-Fi IPv4 address")
                                InfoLine("PORT", "8765")
                                InfoLine("PAIR CODE", pairCode)
                                Text("Keep this code private. Use PhoneBridge only on a trusted local network.", color = Muted, fontSize = 12.sp)
                            }
                        }
                        Card(colors = CardDefaults.cardColors(containerColor = Panel), shape = RoundedCornerShape(20.dp)) {
                            Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                Text("AVAILABLE IN THIS BUILD", color = Muted, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                                Feature("Local companion server", true)
                                Feature("Pair-code protected status API", true)
                                Feature("PC-to-phone file upload endpoint", true)
                                Feature("Automatic PC discovery and live mirroring integration", false)
                                Feature("Notifications, clipboard and audio sync", false)
                            }
                        }
                        Text("PhoneBridge 1.0.1 • Android 8.0+", color = Muted, fontSize = 11.sp, modifier = Modifier.align(Alignment.CenterHorizontally))
                    }
                }
            }
        }
    }

    override fun onStart() {
        super.onStart()
        ContextCompat.registerReceiver(this, stateReceiver, IntentFilter(BridgeServerService.ACTION_STATE), ContextCompat.RECEIVER_NOT_EXPORTED)
        receiverRegistered = true
        serverRunning.value = getSharedPreferences("phonebridge", MODE_PRIVATE).getBoolean("server_running", false)
    }

    override fun onStop() {
        if (receiverRegistered) {
            unregisterReceiver(stateReceiver)
            receiverRegistered = false
        }
        super.onStop()
    }
}

@Composable
private fun InfoLine(label: String, value: String) {
    Row(Modifier.fillMaxWidth().background(Color(0xFF1B2941), RoundedCornerShape(12.dp)).padding(12.dp), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(label, color = Muted, fontSize = 11.sp, fontWeight = FontWeight.Bold)
        Text(value, color = Cyan, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
    }
}

@Composable
private fun Feature(text: String, ready: Boolean) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Text(if (ready) "✓" else "○", color = if (ready) Green else Muted, fontWeight = FontWeight.Bold)
        Spacer(Modifier.width(9.dp))
        Text(text, color = if (ready) Color.White else Muted, fontSize = 13.sp)
    }
}

private fun findIpv4Address(): String? = try {
    val interfaces = Collections.list(NetworkInterface.getNetworkInterfaces())
        .filter { it.isUp && !it.isLoopback }
        .sortedBy { if (it.name.startsWith("wlan", true) || it.name.startsWith("wifi", true)) 0 else 1 }
    interfaces.asSequence()
        .flatMap { Collections.list(it.inetAddresses).asSequence() }
        .firstOrNull { !it.isLoopbackAddress && it.hostAddress?.contains(':') == false }
        ?.hostAddress
} catch (_: Exception) { null }
