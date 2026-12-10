package app.penger

import android.Manifest
import android.content.Context
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.launch

/**
 * The features that follow you around (left behind, last seen, @out to-dos, travel time zone, the
 * stand-up nudge), joined to ListenerService in one place so it only needs a line per hook.
 */
object Around {
    /** Event types from the laptop that these features handle. */
    val EVENTS = setOf("left-behind")

    fun onEvent(context: Context, type: String, value: String) {
        when (type) {
            "left-behind" -> LeftBehind.onLaptop(context, value)
        }
    }

    /** The connection to the laptop just came up. Runs off the connection thread. */
    fun connected(context: Context, scope: CoroutineScope, pairing: Pairing) {
        scope.launch { runCatching { LeftBehind.ask(context, pairing) } }
    }

    /** The service's five-second tick: keeps Android's background scan in step with the switch. */
    fun tick(context: Context, running: Boolean) {
        LeftBehind.sync(context, running && LeftBehind.enabled(context))
    }
}

/** "Around you": the switches for these features. */
@Composable
fun AroundCard(resumeTick: Int) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var leftBehind by remember(resumeTick) { mutableStateOf(LeftBehind.enabled(context)) }
    var note by remember { mutableStateOf<String?>(null) }
    val scanPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
        if (!ok) note = "Without “Nearby devices” the phone can't notice the laptop's beacon."
    }
    Card(modifier = Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Around you", style = MaterialTheme.typography.titleMedium)
            AroundSwitch(
                "Warn me when I leave the laptop behind", leftBehind,
                if (LeftBehind.supported(context)) {
                    "When you walk away from the laptop anywhere but Home, this phone says so. Mark your home " +
                        "Wi-Fi on the laptop: penger place home. The laptop sends a small Bluetooth beacon for it."
                } else "This phone can't watch for the laptop's beacon in the background without using up its battery.",
            ) {
                leftBehind = it
                if (it && !LeftBehind.permitted(context)) scanPermission.launch(Manifest.permission.BLUETOOTH_SCAN)
                scope.launch { note = LeftBehind.setEnabled(context, it) }
            }
            note?.let { Text(it, style = MaterialTheme.typography.bodySmall) }
        }
    }
}

@Composable
internal fun AroundSwitch(title: String, on: Boolean, detail: String, enabled: Boolean = true, onChange: (Boolean) -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            Text(detail, style = MaterialTheme.typography.bodySmall)
        }
        Switch(checked = on, enabled = enabled, onCheckedChange = onChange)
    }
}
