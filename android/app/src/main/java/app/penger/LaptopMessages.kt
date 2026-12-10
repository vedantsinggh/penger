package app.penger

import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import androidx.core.app.NotificationCompat
import org.json.JSONObject

/**
 * Messages the laptop sends with  penger notify  and  penger done . They are only displayed:
 * nothing in them is opened or run.
 */
object LaptopMessages {
    private const val CHANNEL = "laptop_messages"

    private fun channel(context: Context): NotificationManager =
        context.getSystemService(NotificationManager::class.java).also {
            it.createNotificationChannel(
                NotificationChannel(CHANNEL, "Messages from the laptop", NotificationManager.IMPORTANCE_HIGH)
            )
        }

    /** {"title", "text"} */
    fun show(context: Context, id: String, raw: String) {
        val json = runCatching { JSONObject(raw) }.getOrNull() ?: return
        val title = json.optString("title").take(100).ifEmpty { return }
        val text = json.optString("text").take(1000)
        channel(context).notify(
            id.hashCode(),
            NotificationCompat.Builder(context, CHANNEL)
                .setSmallIcon(R.drawable.ic_stat_penger)
                .setContentTitle(title)
                .setContentText(text)
                .setStyle(NotificationCompat.BigTextStyle().bigText(text))
                .setAutoCancel(true)
                .build(),
        )
    }
}
