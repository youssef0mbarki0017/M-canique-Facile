package com.sw20.os;

import android.app.Activity;
import android.os.Bundle;
import android.os.BatteryManager;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.provider.Settings;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.graphics.Color;
import android.view.View;
import android.view.MotionEvent;
import android.os.Handler;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class MainActivity extends Activity {
    private WatchFace face;
    private final Handler handler = new Handler();
    private final Runnable ticker = new Runnable() {
        @Override public void run() {
            if (face != null) face.invalidate();
            handler.postDelayed(this, 1000L);
        }
    };

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN |
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
            View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
        );
        face = new WatchFace(this);
        setContentView(face);
    }

    @Override protected void onResume() {
        super.onResume();
        handler.removeCallbacks(ticker);
        handler.post(ticker);
    }

    @Override protected void onPause() {
        handler.removeCallbacks(ticker);
        super.onPause();
    }

    private int batteryLevel() {
        Intent battery = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        if (battery == null) return -1;
        int level = battery.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
        int scale = battery.getIntExtra(BatteryManager.EXTRA_SCALE, -1);
        if (level < 0 || scale <= 0) return -1;
        return Math.round(level * 100f / scale);
    }

    private class WatchFace extends View {
        private final Paint p = new Paint(3);
        private final int bg = Color.rgb(8, 13, 24);
        private final int cyan = Color.rgb(62, 220, 210);
        private final int white = Color.rgb(245, 248, 255);
        private final int muted = Color.rgb(143, 158, 180);

        WatchFace(Context context) {
            super(context);
            setLayerType(View.LAYER_TYPE_SOFTWARE, null);
        }

        private void text(Canvas c, String s, float x, float y, float size, int color, boolean bold) {
            p.setColor(color);
            p.setTextSize(size);
            p.setTypeface(bold ? Typeface.create("sans-serif", Typeface.BOLD)
                               : Typeface.create("sans-serif", Typeface.NORMAL));
            p.setTextAlign(Paint.Align.CENTER);
            c.drawText(s, x, y, p);
        }

        @Override protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);
            float sx = getWidth() / 240f;
            float sy = getHeight() / 240f;
            canvas.save();
            canvas.scale(sx, sy);
            canvas.drawColor(bg);

            p.setColor(Color.rgb(19, 31, 49));
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth(2);
            canvas.drawCircle(120, 120, 108, p);
            p.setStyle(Paint.Style.FILL);
            p.setColor(cyan);
            canvas.drawCircle(120, 27, 3, p);

            text(canvas, "SW20", 120, 48, 13, cyan, true);
            String time = new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date());
            text(canvas, time, 120, 112,  fifty(), white, true);
            String date = new SimpleDateFormat("EEE, dd MMM", Locale.getDefault()).format(new Date());
            text(canvas, date, 120, 137, 12, muted, false);

            int battery = batteryLevel();
            text(canvas, battery < 0 ? "BATTERY --" : "BATTERY " + battery + "%", 120, 164, 11, muted, true);

            p.setColor(Color.rgb(24, 43, 62));
            canvas.drawRoundRect(39, 181, 201, 215, 12, 12, p);
            text(canvas, "OPEN SETTINGS", 120, 202, 10, cyan, true);
            text(canvas, "Tap the button below", 120, 229, 8, muted, false);
            canvas.restore();
        }

        private float fifty() { return  fiftySize; }
        private final float fiftySize =  fiftyValue();

        private float fiftyValue() { return 42f; }

        @Override public boolean onTouchEvent(MotionEvent event) {
            if (event.getAction() == MotionEvent.ACTION_UP) {
                float x = event.getX() * 240f / Math.max(1, getWidth());
                float y = event.getY() * 240f / Math.max(1, getHeight());
                if (y >= 175 && y <= 220 && x >= 25 && x <= 215) {
                    try {
                        startActivity(new Intent(Settings.ACTION_SETTINGS));
                    } catch (Exception ignored) { }
                } else {
                    invalidate();
                }
                return true;
            }
            return true;
        }
    }
}
