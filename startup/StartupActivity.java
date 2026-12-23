package local.fnv.runtime;

import java.io.File;
import org.libsdl.app.SDLActivity;

public class StartupActivity extends SDLActivity {
    private GameSession session;

    @Override protected void onCreate(android.os.Bundle state) {
        super.onCreate(state);
        if (!PublicGame.ready(this)) {
            android.widget.Toast.makeText(this, "Abre el lanzador para habilitar el almacenamiento.", android.widget.Toast.LENGTH_LONG).show();
            finish();
            return;
        }
        // SDL starts its game thread on resume. Reserve before that, including
        // direct debug launches that bypass LauncherActivity.
        try {
            session = new GameSession();
        } catch (java.io.IOException busy) {
            android.util.Log.w("NewVegas", "Game session unavailable", busy);
            android.widget.Toast.makeText(this, GameSession.BUSY, android.widget.Toast.LENGTH_LONG).show();
            finish();
        }
    }

    @Override protected void onDestroy() {
        try {
            super.onDestroy(); // SDL joins its game thread before releasing the session.
        } finally {
            if (session != null) session.close();
        }
    }

    private boolean cpu28Control() {
        return BuildVariant.CPU28 && !"B".equals(getIntent().getStringExtra("cpu28Preset"));
    }

    @Override
    protected String[] getLibraries() {
        return new String[] { "SDL2", "dxvk_d3d9", cpu28Control() ? "control28" : "main" };
    }

    @Override
    protected String[] getArguments() {
        File game = PublicGame.root();
        if (BuildVariant.CPU29) {
            String v = getIntent().getStringExtra("cpu29Preset");
            if (v == null || !v.matches("[A-E]")) v = "A";
            nativeSetenv("FNV_VARIANT28", "CPU29-" + v);
            nativeSetenv("FNV_CPU29", v);
            nativeSetenv("FNV_PHASE2", "1");
            nativeSetenv("FNV_CACHE_MODE", "W");
            nativeSetenv("FNV_W_FLAGS", "0");
            android.util.Log.i("FNV-CPU29", "mode=" + v);
        } else if (BuildVariant.CPU28) {
            String variant = cpu28Control() ? "A-noPGO" : "B-PGO";
            nativeSetenv("FNV_VARIANT28", variant);
            nativeSetenv("FNV_PHASE2", "1");
            nativeSetenv("FNV_CACHE_MODE", "W");
            nativeSetenv("FNV_W_FLAGS", "0");
            android.util.Log.i("FNV-PGO", "CPU28 " + variant);
        } else if (BuildVariant.PGO27) {
            boolean extra = "B".equals(getIntent().getStringExtra("pgo27Preset"));
            // Keep CPU26's lightweight comparison windows, without LLVM training.
            nativeSetenv("FNV_PHASE2", "1");
            nativeSetenv("FNV_CACHE_MODE", "W");
            nativeSetenv("FNV_W_FLAGS", extra ? "87" : "0");
            android.util.Log.i("FNV-PGO", extra ? "CPU27 B W=87" : "CPU27 A W=0");
        } else if (BuildVariant.CACHE) {
            if (BuildVariant.PHASE2)
                nativeSetenv("FNV_PHASE2", getIntent().getBooleanExtra("phase2", true) ? "1" : "0");
            if (BuildVariant.PHASE5) {
                nativeSetenv("FNV_PROFILE_DIR", getFilesDir().getAbsolutePath());
                String flags = getIntent().getStringExtra("wFlags");
                nativeSetenv("FNV_W_FLAGS", flags != null && flags.matches("0|1|2|4|8|16|32|64|87|127|255") ? flags : "87");
            }
            String mode = getIntent().getStringExtra("cpuMode");
            nativeSetenv("FNV_CACHE_MODE", mode != null && mode.matches(BuildVariant.PHASE5 ? "[A-W]" : BuildVariant.PHASE4 ? "[A-V]" : BuildVariant.PHASE3 ? "[A-T]" : "[A-S]") ? mode : "A");
        }
        String fps = getIntent().getStringExtra("fps");
        nativeSetenv("DXVK_FRAME_RATE", fps != null && fps.matches("24|30|45|60") ? fps : "30");
        if (getIntent().getBooleanExtra("trace", false)) {
            nativeSetenv("LB_LOG", "2");
        }
        if (getIntent().getBooleanExtra("maliPipelineTest", false)) {
            nativeSetenv("LB_MALI_PIPELINE_TEST", "1");
        }
        if (getIntent().getBooleanExtra("disableTouchOverlay", false)) {
            nativeSetenv("LB_TOUCH", "0");
        }
        if (getIntent().getBooleanExtra("captureShaders", false)) {
            File capture = new File(game, "port/shaders");
            capture.mkdirs();
            nativeSetenv("LB_FINAL_SHADER_CAPTURE", capture.getAbsolutePath());
        }
        return new String[] { game.getAbsolutePath() };
    }
}
