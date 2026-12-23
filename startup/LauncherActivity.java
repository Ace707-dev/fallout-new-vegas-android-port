package local.fnv.runtime;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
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
    private static final int FOLDER_REQUEST = 2;
    private static final int FILES_REQUEST = 3;
    private static final int IMPORT_SAVE = 4, EXPORT_SAVE = 5, EXPORT_LOGS = 6;
    private static volatile boolean writing;
    private String chosen;
    private Setting fps, cpuMode, functionProfile, wFlags;
    // The launcher has its own process. Keep one writer across activity recreation.
    private static GameImport transfer;

    private final List<Setting> settings = new ArrayList<>();
    private File game;
    private GraphicsPrefs prefs;
    private Setting resolution;
    private TextView status;
    private Button play;
    private Button folder, files, cancel, details;
    private TextView fileState;
    private ProgressBar progress;
    private final Runnable poll = this::updateImport;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        game = PublicGame.root();
        if (state != null) chosen = state.getString("chosen");
    }

    @Override protected void onResume() {
        super.onResume();
        if (PublicGame.ready(this)) {
            if (fileState == null) render();
            else updateImport();
            return;
        }
        if (fileState != null) fileState.removeCallbacks(poll);
        fileState = null;
        LinearLayout panel = column();
        panel.setBackgroundColor(BACKGROUND);
        panel.setPadding(dp(22), dp(36), dp(22), dp(22));
        panel.addView(text("New Vegas", 30, AMBER));
        boolean granted = PublicGame.allowed(this);
        panel.addView(text(granted ? "No se puede escribir en Almacenamiento interno/New Vegas. Comprueba el espacio disponible."
                : "Activa el acceso a los archivos en Ajustes y vuelve aquí. El permiso es amplio. El juego usará Almacenamiento interno/New Vegas para los datos, partidas, ajustes y registros.", 17, TEXT));
        Button access = action(granted ? "Reintentar" : "Permitir acceso");
        access.setOnClickListener(v -> {
            if (granted) recreate();
            else PublicGame.request(this);
        });
        panel.addView(access);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(panel);
        setContentView(scroll);
    }

    @Override public void onRequestPermissionsResult(int code, String[] permissions, int[] results) {
        super.onRequestPermissionsResult(code, permissions, results);
        if (code == 780 && PublicGame.ready(this)) recreate();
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
        content.addView(text("Archivos y configuración gráfica", 17, MUTED));

        LinearLayout storage = panel(content, "Archivos del juego");
        fileState = text("", 15, TEXT);
        fileState.setPadding(0, dp(6), 0, dp(6));
        storage.addView(fileState);
        details = action("Ver archivos pendientes");
        details.setOnClickListener(v -> new AlertDialog.Builder(this)
                .setTitle("Archivos pendientes")
                .setMessage(String.join("\n", GameFiles.missing(game))
                        + "\n\nUsa el ejecutable desempaquetado de Steam 1.4.0.525 compatible con este port.")
                .setPositiveButton("Cerrar", null).show());
        storage.addView(details);
        LinearLayout actions = new LinearLayout(this);
        folder = action("Elegir carpeta");
        files = action("Elegir archivos");
        folder.setOnClickListener(v -> pick(true));
        files.setOnClickListener(v -> pick(false));
        actions.addView(folder, new LinearLayout.LayoutParams(0, -2, 1));
        actions.addView(files, new LinearLayout.LayoutParams(0, -2, 1));
        storage.addView(actions);
        storage.addView(text("Almacenamiento interno/New Vegas\nSi ya están aquí, no necesitas importarlos. Ambas versiones comparten partidas y ajustes. Usa una a la vez.", 13, MUTED));
        progress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        progress.setProgressTintList(ColorStateList.valueOf(AMBER));
        storage.addView(progress, new LinearLayout.LayoutParams(-1, dp(14)));
        cancel = action("Cancelar importación");
        cancel.setOnClickListener(v -> {
            if (transfer != null) transfer.cancelled = true;
            cancel.setEnabled(false);
        });
        storage.addView(cancel);
        Button verify = action("Verificar archivos base");
        verify.setOnClickListener(v -> documentTask(() -> {
            GameFiles.verify(game);
            return "Archivos requeridos presentes. Ejecutable y cabeceras verificados.";
        }));
        storage.addView(verify);
        LinearLayout saves = panel(content, "Partidas y diagnóstico");
        Button receive = action("Importar partida .fos");
        receive.setOnClickListener(v -> document(IMPORT_SAVE, null));
        saves.addView(receive);
        Button send = action("Exportar partida");
        send.setOnClickListener(v -> {
            File[] list = PortableFiles.list(game);
            if (list.length == 0) { showError("No hay partidas guardadas."); return; }
            String[] names = new String[list.length];
            for (int i=0; i<list.length; i++) names[i] = list[i].getName();
            new AlertDialog.Builder(this).setTitle("Exportar una copia")
                    .setItems(names, (dialog, index) -> {
                        chosen = names[index];
                        document(EXPORT_SAVE, chosen);
                    }).show();
        });
        saves.addView(send);
        Button report = action("Exportar diagnóstico .zip");
        report.setOnClickListener(v -> document(EXPORT_LOGS, "NewVegas-diagnostico.zip"));
        saves.addView(report);
        saves.addView(text("El informe puede incluir rutas y nombres de archivo. Revísalo antes de compartirlo.", 13, MUTED));

        try {
            prefs = new GraphicsPrefs(game);
            if (BuildVariant.CPU29) {
                LinearLayout cpu = panel(content, "CPU29 · ARM64");
                String selected = getPreferences(0).getString("cpu29Preset", "A");
                cpuMode = new Setting(cpu, "Configuración", null, null, selected.matches("[A-E]") ? selected : "A",
                        new String[]{"A · Control", "B · Vectores", "C · Esferas", "D · Memoria", "E · Visibilidad"},
                        new String[]{"A","B","C","D","E"});
                cpu.addView(text("A usa la base de CPU28 sin PGO. Cada opción añade una mejora a la anterior.", 14, MUTED));
                cpu.addView(text("B  ·  Asignación y resta de vectores\nC  ·  Unión de esferas envolventes\nD  ·  Búsqueda de páginas libres con NEON\nE  ·  Recorrido de hijos visibles", 14, TEXT));
                cpu.addView(text("Para comparar, vuelve al launcher y carga la misma partida con la siguiente opción.", 14, MUTED));
            } else if (BuildVariant.CPU28) {
                LinearLayout cpu = panel(content, "CPU28 · Estabilidad");
                String saved = getPreferences(0).getString("cpu28Preset", "A");
                cpuMode = new Setting(cpu, "Configuración", null, null, "B".equals(saved) ? "B" : "A",
                        new String[]{"A · Sin PGO", "B · Con PGO"}, new String[]{"A", "B"});
                cpu.addView(text("Ambas usan la base V y las mismas protecciones. Prueba el mismo recorrido en cada una. Sal del juego antes de cambiar la configuración.", 14, MUTED));
            } else if (BuildVariant.PGO27) {
                LinearLayout cpu = panel(content, "CPU27 · PGO");
                String saved = getPreferences(0).getString("pgo27Preset", "A");
                cpuMode = new Setting(cpu, "Configuración", null, null, "B".equals(saved) ? "B" : "A",
                        new String[]{"A · Base V", "B · CPU + Vulkan"}, new String[]{"A", "B"});
                cpu.addView(text("Ambas usan PGO. A conserva las optimizaciones de V. B añade ajustes de CPU y caché Vulkan. Para cambiar de configuración, sal del juego y vuelve a iniciarlo desde aquí.", 14, MUTED));
            } else if (BuildVariant.CACHE) {
                LinearLayout cpu = panel(content, "Prueba de CPU");
                String previous = BuildVariant.PHASE5 ? getPreferences(0).getString("phase5Mode", "W") : BuildVariant.PHASE4 ? getPreferences(0).getString("phase4LoopMode", "V") : BuildVariant.PHASE3 ? getPreferences(0).getString("phase3Mode", "T") : getPreferences(0).getString("cpuMode", "A");
                String[] modes =
                        new String[]{"A · Original", "B · VS", "C · Sampler", "D · VS + Sampler", "E · D + PS", "F · E + perfil de dibujo", "G · F + detalle de pasadas", "H · G + matrices ARM64", "I · Inversa ARM64 + perfil mínimo", "J · I + iluminación ARM64", "K · J + proyección ARM64 y perfil de luces", "L · Proyección NEON + perfil de luces", "M · L + consultas COM agrupadas", "N · M + caché de búferes", "O · M + NEON con perfil reducido", "P · O + tareas en núcleos 4–7 y CPU por hilo", "Q · P + texturas, luces y trabajadores lineales", "R · Texturas y luces de Q con núcleos de P", "S · R + funciones completas de textura"};
                String[] keys =
                        new String[]{"A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","Q","R","S"};
                if (BuildVariant.PHASE3) {
                    modes = Arrays.copyOf(modes, modes.length + 1);
                    keys = Arrays.copyOf(keys, keys.length + 1);
                    modes[modes.length - 1] = "T · S + NiTransform NEON";
                    keys[keys.length - 1] = "T";
                }
                if (BuildVariant.PHASE4) {
                    modes = Arrays.copyOf(modes, modes.length + 1);
                    keys = Arrays.copyOf(keys, keys.length + 1);
                    modes[modes.length - 1] = "U · T + visibilidad ARM64";
                    keys[keys.length - 1] = "U";
                    modes = Arrays.copyOf(modes, modes.length + 1);
                    keys = Arrays.copyOf(keys, keys.length + 1);
                    modes[modes.length - 1] = "V · U + bucle DoCulling ARM64";
                    keys[keys.length - 1] = "V";
                }
                if (BuildVariant.PHASE5) {
                    modes = Arrays.copyOf(modes, modes.length + 1);
                    keys = Arrays.copyOf(keys, keys.length + 1);
                    modes[modes.length - 1] = "W · V + pruebas de CPU y Vulkan";
                    keys[keys.length - 1] = "W";
                }
                cpuMode = new Setting(cpu, "Modo", null, null, previous, modes, keys);
                if (BuildVariant.PHASE5) {
                    wFlags = new Setting(cpu, "Solo para W", null, null,
                        getPreferences(0).getString("sweep26Flags", "255"),
                        new String[]{"Comparar W automáticamente · cámara fija", "CPU + Vulkan", "Solo descriptores Vulkan", "Solo registros", "Solo llamadas virtuales",
                            "Solo orden de memoria", "Solo matemáticas x87", "Solo geometría estática", "Solo vectores y esferas",
                            "Todas las optimizaciones", "Control sin cambios de W"},
                        new String[]{"255","87","1","2","4","8","16","32","64","127","0"});
                    cpu.addView(text("La comparación empieza tras 3 ventanas con escena activa. Mantén la cámara fija unos 20 min. Al terminar vuelve al control. Para jugar normalmente elige CPU + Vulkan.", 14, MUTED));
                }
                if (BuildVariant.PHASE2) {
                    functionProfile = new Setting(cpu, "Perfilador de funciones", null, null,
                            getPreferences(0).getString(BuildVariant.PHASE4 ? "phase4Profile" : BuildVariant.PHASE3 ? "phase3Profile" : "phase2", "1"),
                            new String[]{BuildVariant.PHASE3 ? "Ligero · 1 de cada 128 llamadas" : "Activo · 6 cuadros de cada 600", "Desactivado"}, new String[]{"1", "0"});
                    cpu.addView(text(BuildVariant.PHASE4 ? "V agrupa los planos de cada objeto. U los prueba por separado. T conserva el cálculo original. Los tres registran visibilidad, afinidad y esperas en New Vegas/port, incluso con el perfil ligero apagado." : BuildVariant.PHASE3 ? "T combina rotación, escala y posición con NEON. Compara con S en la misma escena. El perfil ligero toma 6 cuadros de cada 600 y guarda functions-v3.tsv." : "Guarda mediciones en New Vegas/port/functions-v2.tsv. Puede causar tirones breves durante el muestreo.", 14, MUTED));
                }
                cpu.addView(text("A sin cachés adicionales, B constantes de vértices, C estados de muestreo, D ambas y E añade la caché de constantes de píxeles a D. F conserva E y mide la CPU de geometría y dibujo sin cambiar los gráficos. G desglosa las pasadas normales y las llamadas a D3D9. H conserva G y acelera las matrices compatibles con comprobaciones automáticas. I usa las cachés de E, la inversa ARM64 y un registro reducido. J extiende la inversa de I a cuatro pasadas de iluminación. K añade la multiplicación de matrices ARM64 con verificación y mide iluminación y constantes. L conserva el perfil de K y acelera la variante vectorial de D3DX con NEON. M agrupa consultas del dispositivo y sus recursos, y mide configuraciones repetidas de búferes. N evita repetir la configuración de búferes de vértices e índices y verifica el estado del controlador. O conserva las consultas agrupadas de M y la proyección NEON, con medición reducida y sin la caché de búferes de N. P conserva O y en el Pixel 7 permite que los trabajadores de la cola de tareas usen los núcleos 4 a 7. Mide CPU por hilo cada 300 cuadros. Q añade rutas nativas para texturas y constantes de luz y permite a los trabajadores lineales usar los núcleos 4 a 7 en el Pixel 7. R conserva las rutas de Q con los núcleos de P. S reemplaza SetTextureMode y SetSamplerState completos sobre R. El modo se aplica al iniciar la partida.", 14, MUTED));
            }
            LinearLayout image = panel(content, "Imagen");
            fps = new Setting(image, "Límite de FPS", null, null,
                    prefs.get("NewVegasAndroid", "FrameLimit", "30"), new String[]{"24","30","45","60"},
                    new String[]{"24","30","45","60"});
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

        content.addView(text("v0.1.0-alpha.4 · Port no oficial de Ace707-dev\nBasado en Skyrim Android de Toby Tomkinson, SDL2 y DXVK Native.", 13, MUTED));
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
        play.setOnClickListener(view -> launch());
        footer.addView(play, new LinearLayout.LayoutParams(-1, dp(56)));
        updateImport();
    }

    private Button action(String label) {
        Button button = new Button(this);
        button.setText(label);
        button.setAllCaps(false);
        button.setTextSize(14);
        button.setTextColor(AMBER);
        button.setBackgroundTintList(ColorStateList.valueOf(0xff3a3022));
        return button;
    }

    private void pick(boolean tree) {
        if (transfer != null || writing) return;
        Intent intent = new Intent(tree ? Intent.ACTION_OPEN_DOCUMENT_TREE : Intent.ACTION_OPEN_DOCUMENT);
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        if (!tree) {
            intent.addCategory(Intent.CATEGORY_OPENABLE);
            intent.setType("*/*");
            intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        }
        try {
            startActivityForResult(intent, tree ? FOLDER_REQUEST : FILES_REQUEST);
        } catch (ActivityNotFoundException failure) {
            showError("No se encontró el selector de archivos de Android.");
        }
    }

    @Override protected void onStop() {
        if (fileState != null) fileState.removeCallbacks(poll);
        super.onStop();
    }

    private void updateImport() {
        if (fileState == null) return;
        fileState.removeCallbacks(poll);
        if (writing) {
            play.setEnabled(false);
            fileState.postDelayed(poll, 250);
            return;
        }
        if (transfer != null && transfer.done) {
            showError(transfer.message);
            transfer = null;
        }
        boolean busy = transfer != null;
        folder.setEnabled(!busy);
        files.setEnabled(!busy);
        progress.setVisibility(busy ? TextView.VISIBLE : TextView.GONE);
        cancel.setVisibility(busy ? TextView.VISIBLE : TextView.GONE);
        if (busy) {
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            play.setEnabled(false);
            details.setVisibility(TextView.GONE);
            cancel.setEnabled(!transfer.cancelled);
            fileState.setText(transfer.cancelled ? "Cancelando…" : transfer.message);
            progress.setIndeterminate(transfer.percent < 0);
            progress.setProgress(transfer.percent);
            fileState.postDelayed(poll, 250);
            return;
        }
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        List<String> missing = GameFiles.missing(game);
        boolean ready = missing.isEmpty();
        details.setVisibility(ready ? TextView.GONE : TextView.VISIBLE);
        fileState.setText(ready ? "Archivos base listos para jugar" : missing.size() == 1
                ? "Falta " + missing.get(0) : "Faltan " + missing.size() + " archivos base");
        play.setEnabled(ready && prefs != null);
        play.setText(ready ? "Jugar" : "Jugar · Faltan archivos");
        play.setAlpha(ready && prefs != null ? 1f : 0.55f);
    }

    private void launch() {
        if (writing || transfer != null || !GameFiles.missing(game).isEmpty()) {
            updateImport();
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
            prefs.put("NewVegasAndroid", "FrameLimit", fps.value());
            // Avoid rewriting the running game's preferences. StartupActivity
            // takes the definitive lock in its own process before SDL resumes.
            GameSession reservation;
            try {
                reservation = new GameSession();
            } catch (IOException busy) {
                showError(GameSession.BUSY);
                return;
            }
            try {
                // The other Fallout launcher writes its emulated adapter into the shared INI.
                // This bridge reports the Mali name on Pixel 7. A mismatch exits before Present.
                if ("panther".equals(android.os.Build.DEVICE)
                        && "NVIDIA GeForce GTX 1050 Ti".equalsIgnoreCase(
                                prefs.get("Display", "sD3DDevice", ""))) {
                    prefs.put("Display", "sD3DDevice", "Mali-G710");
                    android.util.Log.i("NewVegas", "Restored Pixel 7 D3D adapter in shared preferences");
                }
                prefs.save(width, height);
            } finally {
                reservation.close();
            }
            play.setEnabled(false);
            Intent launch = new Intent(this, StartupActivity.class).putExtra("fps", fps.value());
            if (BuildVariant.CPU29) {
                launch.putExtra("cpu29Preset", cpuMode.value());
                getPreferences(0).edit().putString("cpu29Preset", cpuMode.value()).apply();
            } else if (BuildVariant.CPU28) {
                launch.putExtra("cpu28Preset", cpuMode.value());
                getPreferences(0).edit().putString("cpu28Preset", cpuMode.value()).apply();
            } else if (BuildVariant.PGO27) {
                String preset = cpuMode.value();
                launch.putExtra("pgo27Preset", preset);
                getPreferences(0).edit().putString("pgo27Preset", preset).apply();
            } else if (BuildVariant.CACHE) {
                if (BuildVariant.PHASE2) {
                    launch.putExtra("phase2", "1".equals(functionProfile.value()));
                    getPreferences(0).edit().putString(BuildVariant.PHASE4 ? "phase4Profile" : BuildVariant.PHASE3 ? "phase3Profile" : "phase2", functionProfile.value()).apply();
                }
                launch.putExtra("cpuMode", cpuMode.value());
                if (BuildVariant.PHASE5) {
                    launch.putExtra("wFlags", wFlags.value());
                    getPreferences(0).edit().putString("sweep26Flags", wFlags.value()).apply();
                }
                getPreferences(0).edit().putString(BuildVariant.PHASE5 ? "phase5Mode" : BuildVariant.PHASE4 ? "phase4LoopMode" : BuildVariant.PHASE3 ? "phase3Mode" : "cpuMode", cpuMode.value()).apply();
            }
            startActivityForResult(launch, GAME_REQUEST);
        } catch (NumberFormatException failure) {
            showError("Selecciona una resolución de la lista.");
        } catch (IOException failure) {
            showError("No se pudieron guardar los ajustes. " + failure.getMessage());
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (!PublicGame.ready(this)) return;
        if (requestCode == GAME_REQUEST) {
            render();
        } else if (requestCode >= IMPORT_SAVE && requestCode <= EXPORT_LOGS &&
                resultCode == RESULT_OK && data != null && data.getData() != null) {
            android.net.Uri uri = data.getData();
            String name = chosen;
            documentTask(() -> {
                if (requestCode == IMPORT_SAVE) {
                    String title = null;
                    try (android.database.Cursor cursor = getContentResolver().query(uri,
                            new String[]{android.provider.OpenableColumns.DISPLAY_NAME}, null, null, null)) {
                        if (cursor != null && cursor.moveToFirst()) title = cursor.getString(0);
                    }
                    try (java.io.InputStream in = getContentResolver().openInputStream(uri)) {
                        return "Importada · " + PortableFiles.receive(game, title, in);
                    }
                }
                try (java.io.OutputStream out = getContentResolver().openOutputStream(uri, "wt")) {
                    if (requestCode == EXPORT_LOGS) {
                        PortableFiles.diagnostics(game, out, "0.1.0-alpha.4\n" + android.os.Build.MODEL
                                + "\nAndroid " + android.os.Build.VERSION.RELEASE + "\n");
                    } else {
                        if (!GameFiles.safeName(name) || !name.toLowerCase(java.util.Locale.ROOT).endsWith(".fos"))
                            throw new IOException("Selecciona otra vez la partida.");
                        try (java.io.InputStream in = new java.io.FileInputStream(new File(PortableFiles.saves(game),name))) {
                            PortableFiles.copy(in, out, Long.MAX_VALUE);
                        }
                    }
                }
                return "Copia exportada.";
            });
        } else if ((requestCode == FOLDER_REQUEST || requestCode == FILES_REQUEST)
                && resultCode == RESULT_OK && data != null && transfer == null) {
            status.setVisibility(TextView.GONE);
            transfer = new GameImport(getApplicationContext().getContentResolver(), game, data,
                    requestCode == FOLDER_REQUEST);
            new Thread(transfer, "NewVegasImport").start();
            updateImport();
        }
    }

    @Override protected void onSaveInstanceState(Bundle state) {
        state.putString("chosen", chosen);
        super.onSaveInstanceState(state);
    }

    private void document(int code, String name) {
        if (transfer != null || writing) { showError("Espera a que termine la operación."); return; }
        Intent intent = new Intent(name == null ? Intent.ACTION_OPEN_DOCUMENT : Intent.ACTION_CREATE_DOCUMENT)
                .addCategory(Intent.CATEGORY_OPENABLE)
                .setType(name == null ? "*/*" : code == EXPORT_LOGS ? "application/zip" : "application/octet-stream");
        if (name != null) intent.putExtra(Intent.EXTRA_TITLE, name);
        try { startActivityForResult(intent, code); }
        catch (ActivityNotFoundException e) { showError("No se encontró un gestor de archivos."); }
    }

    private interface Task { String run() throws IOException; }
    private void documentTask(Task task) {
        if (transfer != null || writing) { showError("Espera a que termine la operación."); return; }
        writing = true;
        showError("Procesando archivos…");
        updateImport();
        new Thread(() -> {
            String result;
            try { result = task.run(); }
            catch (IOException | RuntimeException e) { result = "No se completó la operación. " + e.getMessage(); }
            final String message = result;
            runOnUiThread(() -> {
                writing = false;
                if (!isDestroyed()) { showError(message); updateImport(); }
            });
        }, "NewVegasDocument").start();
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
