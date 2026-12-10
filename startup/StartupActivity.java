package local.fnv.runtime;

import java.io.File;
import org.libsdl.app.SDLActivity;

public class StartupActivity extends SDLActivity {
    @Override
    protected String[] getLibraries() {
        return new String[] { "SDL2", "dxvk_d3d9", "main" };
    }

    @Override
    protected String[] getArguments() {
        File game = new File(getFilesDir(), "game");
        game.mkdirs();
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
