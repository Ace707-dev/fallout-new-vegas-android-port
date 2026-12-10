package local.fnv.runtime;

import android.app.Activity;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.TextView;
import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

public final class LauncherActivity extends Activity {
    private static final int BACKGROUND = 0xff171511;
    private static final int PANEL = 0xff242019;
    private static final int TEXT = 0xfff3e9d7;
    private static final int MUTED = 0xffc7b89f;
    private static final int AMBER = 0xffffc469;
    private static final int GAME_REQUEST = 1;

    private final List<Setting> settings = new ArrayList<>();
    private File game;
    private GraphicsPrefs prefs;
    private Setting resolution;
    private TextView status;
    private Button play;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        game = new File(getFilesDir(), "game");
        render();
    }

    private void render() {
        settings.clear();
        getWindow().setStatusBarColor(BACKGROUND);
        getWindow().setNavigationBarColor(BACKGROUND);
        LinearLayout root = column();
        root.setBackgroundColor(BACKGROUND);
        setContentView(root);

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        LinearLayout content = column();
        content.setPadding(dp(22), dp(22), dp(22), dp(16));
        scroll.addView(content);
        TextView title = text("Fallout: New Vegas", 30, AMBER);
        title.setTypeface(Typeface.create("sans-serif-condensed", Typeface.BOLD));
        content.addView(title);
        content.addView(text("Configuración gráfica", 17, MUTED));

        try {
            prefs = new GraphicsPrefs(game);
            LinearLayout image = panel(content, "Imagen");
            String width = prefs.get("Display", "iSize W", "1280");
            String height = prefs.get("Display", "iSize H", "720");
            resolution = new Setting(image, "Resolución", null, null, width + "x" + height,
                    new String[]{"960 × 540", "1024 × 576", "1152 × 648", "1280 × 720", "1600 × 900", "1920 × 1080"},
                    new String[]{"960x540", "1024x576", "1152x648", "1280x720", "1600x900", "1920x1080"});
            setting(image, "Antialiasing", "Display", "iMultiSample", "0",
                    new String[]{"Ninguno", "1×", "2×", "4×", "8×"}, new String[]{"0", "1", "2", "4", "8"});
            setting(image, "Filtro anisotrópico", "Display", "iMaxAnisotropy", "1",
                    new String[]{"Ninguno", "2×", "4×", "8×", "16×"}, new String[]{"1", "2", "4", "8", "16"});
            setting(image, "Calidad de texturas", "Display", "iTexMipMapSkip", "1",
                    new String[]{"Baja", "Media", "Alta"}, new String[]{"2", "1", "0"});

            LinearLayout scene = panel(content, "Entorno");
            toggle(scene, "Sombras", "Display", "bDrawShadows");
            toggle(scene, "Reflejos del agua", "Water", "bUseWaterReflections");
            distance(scene, "Distancia de personajes", "fLODFadeOutMultActors", "2.0");
            distance(scene, "Distancia de objetos", "fLODFadeOutMultObjects", "1.0");
            distance(scene, "Distancia de objetos pequeños", "fLODFadeOutMultItems", "1.0");
        } catch (IOException failure) {
            prefs = null;
            content.addView(text("No se pudo leer FalloutPrefs.ini. " + failure.getMessage(), 15, AMBER));
        }

        LinearLayout footer = column();
        footer.setPadding(dp(22), dp(8), dp(22), dp(12));
        root.addView(footer);
        status = text("", 14, AMBER);
        status.setVisibility(TextView.GONE);
        footer.addView(status);
        play = new Button(this);
        play.setText("Jugar");
        play.setTextColor(BACKGROUND);
        play.setTextSize(17);
        play.setBackgroundTintList(ColorStateList.valueOf(AMBER));
        play.setEnabled(prefs != null);
        play.setOnClickListener(view -> launch());
        footer.addView(play, new LinearLayout.LayoutParams(-1, dp(56)));
    }

    private void launch() {
        if (!new File(game, "FalloutNV.exe.unpacked.exe").isFile() ||
                !new File(game, "Data/FalloutNV.esm").isFile()) {
            showError("Faltan los archivos de New Vegas. Carga los datos de tu copia de Steam antes de jugar.");
            return;
        }
        try {
            String[] dimensions = resolution.value().split("x", -1);
            int width = Integer.parseInt(dimensions[0]);
            int height = Integer.parseInt(dimensions[1]);
            if (width <= 0 || height <= 0) throw new NumberFormatException();
            prefs.put("Display", "iSize W", Integer.toString(width));
            prefs.put("Display", "iSize H", Integer.toString(height));
            for (Setting setting : settings) prefs.put(setting.section, setting.key, setting.value());
            prefs.save(width, height);
            play.setEnabled(false);
            startActivityForResult(new Intent(this, StartupActivity.class), GAME_REQUEST);
        } catch (NumberFormatException failure) {
            showError("Selecciona una resolución de la lista.");
        } catch (IOException failure) {
            showError("No se pudieron guardar los ajustes. " + failure.getMessage());
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == GAME_REQUEST) render();
    }

    private void showError(String message) {
        status.setText(message);
        status.setVisibility(TextView.VISIBLE);
    }

    private void toggle(LinearLayout panel, String label, String section, String key) {
        setting(panel, label, section, key, "0",
                new String[]{"No", "Sí"}, new String[]{"0", "1"});
    }

    private void distance(LinearLayout panel, String label, String key, String fallback) {
        setting(panel, label, "LOD", key, fallback,
                new String[]{"Cerca", "Media", "Lejos"}, new String[]{"1.0", "2.0", "3.0"});
    }

    private void setting(LinearLayout panel, String label, String section, String key, String fallback,
                         String[] labels, String[] values) {
        settings.add(new Setting(panel, label, section, key, prefs.get(section, key, fallback), labels, values));
    }

    private final class Setting {
        final String section;
        final String key;
        final Spinner spinner;
        final List<String> values;

        Setting(LinearLayout panel, String label, String section, String key, String current,
                String[] labels, String[] values) {
            this.section = section;
            this.key = key;
            this.values = new ArrayList<>(Arrays.asList(values));
            List<String> display = new ArrayList<>(Arrays.asList(labels));
            int selection = this.values.indexOf(current);
            if (selection < 0 && "LOD".equals(section)) {
                for (int i = 0; i < values.length; i++) {
                    if (current.matches(java.util.regex.Pattern.quote(values[i]) + "0*")) {
                        selection = i;
                        this.values.set(i, current);
                        break;
                    }
                }
            }
            if (selection < 0) {
                selection = this.values.size();
                this.values.add(current);
                display.add("Actual · " + current.replace("x", " × "));
            }

            LinearLayout row = new LinearLayout(LauncherActivity.this);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setMinimumHeight(dp(52));
            TextView name = text(label, 15, TEXT);
            row.addView(name, new LinearLayout.LayoutParams(0, -2, 1));
            spinner = new Spinner(LauncherActivity.this, Spinner.MODE_DROPDOWN);
            spinner.setContentDescription(label);
            spinner.setBackgroundTintList(ColorStateList.valueOf(AMBER));
            spinner.setMinimumHeight(dp(48));
            ArrayAdapter<String> adapter = new ArrayAdapter<>(LauncherActivity.this,
                    android.R.layout.simple_spinner_item, display);
            adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
            spinner.setAdapter(adapter);
            spinner.setSelection(selection);
            row.addView(spinner, new LinearLayout.LayoutParams(dp(144), -2));
            panel.addView(row);
        }

        String value() {
            return values.get(spinner.getSelectedItemPosition());
        }
    }

    private LinearLayout panel(LinearLayout content, String name) {
        LinearLayout panel = column();
        GradientDrawable background = new GradientDrawable();
        background.setColor(PANEL);
        background.setCornerRadius(dp(12));
        panel.setBackground(background);
        panel.setPadding(dp(16), dp(12), dp(12), dp(8));
        LinearLayout.LayoutParams box = new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, -2);
        box.topMargin = dp(18);
        content.addView(panel, box);
        panel.addView(text(name, 16, AMBER));
        return panel;
    }

    private LinearLayout column() {
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        return layout;
    }

    private TextView text(String value, float size, int color) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(color);
        return view;
    }

    private int dp(float value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
