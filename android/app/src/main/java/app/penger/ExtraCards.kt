package app.penger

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
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp

/** Cards for the smaller features, kept out of MainActivity so it stays readable. */

@Composable
fun BatteryCard() {
    val context = LocalContext.current
    var on by remember { mutableStateOf(BatteryBridge.enabled(context)) }
    val laptop by BatteryBridge.laptop.collectAsState()
    val phone by BatteryBridge.phone.collectAsState()
    Card(modifier = Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("Share battery with the laptop", style = MaterialTheme.typography.titleMedium)
                    Text(
                        if (!on) "Off" else "Laptop: ${laptop ?: "not heard yet"}" + (phone?.let { " · This phone: $it" } ?: ""),
                        style = MaterialTheme.typography.bodyMedium,
                    )
                }
                Switch(checked = on, onCheckedChange = {
                    on = it
                    BatteryBridge.setEnabled(context, it)
                })
            }
            Text(
                "Each device shows the other's battery. The laptop tells you when this phone drops to 15% " +
                    "(plug it into the laptop), and this phone tells you when the laptop does. The laptop can " +
                    "also remind you to unplug at 80%: switch that on in  penger settings .",
                style = MaterialTheme.typography.bodySmall,
            )
        }
    }
}
