package dev.ace707.reader

import android.app.Activity
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.view.WindowManager
import android.widget.*
import android.view.View
import android.text.InputType
import android.view.inputmethod.EditorInfo
import java.util.concurrent.CompletableFuture
import java.security.Security
import org.bouncycastle.jce.provider.BouncyCastleProvider
import `in`.dragonbra.javasteam.util.crypto.CryptoHelper
import com.google.zxing.BarcodeFormat
import com.google.zxing.qrcode.QRCodeWriter
import `in`.dragonbra.javasteam.enums.EResult
import `in`.dragonbra.javasteam.steam.authentication.*
import `in`.dragonbra.javasteam.steam.handlers.steamcloud.SteamCloud
import `in`.dragonbra.javasteam.steam.handlers.steamuser.*
import `in`.dragonbra.javasteam.steam.handlers.steamuser.callback.LoggedOnCallback
import `in`.dragonbra.javasteam.steam.steamclient.SteamClient
import `in`.dragonbra.javasteam.steam.steamclient.callbacks.*
import kotlinx.coroutines.*
import kotlinx.coroutines.future.await
import java.text.DateFormat
import java.util.Locale

class ReaderActivity : Activity() {
    private lateinit var column: LinearLayout
    private var work: Job? = null
    private var generation = 0
    private val amber = Color.rgb(255,201,104)
    private fun dp(n: Int) = (resources.displayMetrics.density * n).toInt()
    private fun label(s: String, size: Int = 16, color: Int = Color.WHITE) {
        column.addView(TextView(this).apply {
            text = s
            textSize = size.toFloat()
            setTextColor(color)
            setPadding(0,dp(8),0,dp(8))
            isSaveEnabled = false
        })
    }
    private fun action(caption: String, block: () -> Unit) {
        column.addView(Button(this).apply {
            text = caption
            isAllCaps = false
            setTextColor(Color.BLACK)
            backgroundTintList = android.content.res.ColorStateList.valueOf(amber)
            setOnClickListener { block() }
        }, LinearLayout.LayoutParams(-1,dp(60)))
    }
    private fun header() {
        clearInput()
        column.removeAllViews()
        label("FALLOUT   /   NEW VEGAS",14,amber)
        label("Steam Cloud",31)
        label("SOLO LECTURA   ·   22380",13,amber)
        (column.parent as ScrollView).scrollTo(0,0)
    }
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        column = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(24),dp(52),dp(24),dp(52))
        }
        setContentView(ScrollView(this).apply {
            setBackgroundColor(Color.rgb(20,25,28))
            addView(column)
        })
        home()
    }
    private var awaitingGuard = false
    private var passwordBox: EditText? = null
    private fun clearInput() {
        passwordBox?.text?.clear()
        passwordBox = null
    }
    private fun home() {
        awaitingGuard = false
        clearInput()
        generation++
        work?.cancel()
        work = null
        header()
        label("Steam Guard en este teléfono",21)
        label("Conecta con JavaSteam y aprueba el acceso en la aplicación de Steam. La contraseña se procesa en el teléfono y no se guarda.",16)
        action("Conectar con Steam Guard") { query(true) }
        label("Steam autoriza una sesión de cliente. El lector solo pide la lista de partidas y se desconecta al terminar. No tiene acceso a tus archivos.",14)
        label("Otras opciones",20)
        label("Consulta la nube en el navegador si prefieres introducir la contraseña exclusivamente en Steam.",15)
        action("Abrir Steam Cloud en la web") {
            try {
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://store.steampowered.com/account/remotestorageapp/?appid=22380")))
            } catch (_: android.content.ActivityNotFoundException) {
                label("No hay navegador disponible.")
            }
        }
        label("Si usas Steam Guard en otro dispositivo, puedes escanear un QR.",15)
        action("Conectar con QR") { query(false) }
    }
    override fun onStop() {
        super.onStop()
        clearInput()
        if (work != null && !awaitingGuard && work?.isActive == true) home()
    }
    override fun onDestroy() {
        generation++
        work?.cancel()
        super.onDestroy()
    }
    private fun field(title: String, secret: Boolean): EditText {
        val box = EditText(this).apply {
            hint = title
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS or
                (if (secret) InputType.TYPE_TEXT_VARIATION_PASSWORD else InputType.TYPE_TEXT_VARIATION_NORMAL)
            imeOptions = EditorInfo.IME_FLAG_NO_PERSONALIZED_LEARNING or
                (if (secret) EditorInfo.IME_ACTION_DONE else EditorInfo.IME_ACTION_NEXT)
            isSingleLine = true
            isSaveEnabled = false
            importantForAutofill = View.IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS
            if (android.os.Build.VERSION.SDK_INT >= 29)
                importantForContentCapture = View.IMPORTANT_FOR_CONTENT_CAPTURE_NO_EXCLUDE_DESCENDANTS
        }
        column.addView(box)
        return box
    }

    // Only the official mobile approval prompt is supported here.
    private class Guard(val prompt: () -> Unit) : IAuthenticator {
        var codeRequired = false
        override fun acceptDeviceConfirmation(): CompletableFuture<Boolean> {
            prompt()
            return CompletableFuture.completedFuture(true)
        }
        private fun noCode(): CompletableFuture<String> {
            codeRequired = true
            return CompletableFuture<String>().apply {
                completeExceptionally(IllegalStateException("Steam Guard push required"))
            }
        }
        override fun getDeviceCode(previousCodeWasIncorrect: Boolean) = noCode()
        override fun getEmailCode(email: String?, previousCodeWasIncorrect: Boolean) = noCode()
    }

    private fun query(useGuard: Boolean) {
        val ticket = ++generation
        fun display(block: () -> Unit) = runOnUiThread {
            if (ticket == generation && !isDestroyed && !isFinishing) {
                header()
                block()
                action("Volver y borrar vista") { home() }
            }
        }
        display { label("Conectando a Steam…") }
        work = CoroutineScope(Dispatchers.IO).launch {
            var phase = "cifrado"
            val guard = Guard {
                display {
                    awaitingGuard = true
                    label("Confirma en Steam Guard",22,amber)
                    label("Abre Steam en este teléfono, revisa la solicitud de New Vegas Cloud Reader y vuelve aquí después de aprobarla. Tienes hasta 3 minutos.")
                    action("Abrir Steam") {
                        val intent = packageManager.getLaunchIntentForPackage("com.valvesoftware.android.steam.community")
                        if (intent != null) startActivity(intent)
                        else Toast.makeText(this@ReaderActivity, "Abre Steam manualmente desde su notificación.", Toast.LENGTH_LONG).show()
                    }
                }
            }
            var client: SteamClient? = null
            val scope = CoroutineScope(Dispatchers.IO + SupervisorJob())
            try {
                // JavaSteam selects BC by provider name. Android's built-in subset
                // lacks the required RSA transformation. This only affects this process.
                if (Security.getProvider("BC") !is BouncyCastleProvider) {
                    val bc = BouncyCastleProvider()
                    Security.removeProvider("BC")
                    check(Security.addProvider(bc) > 0)
                }
                javax.crypto.Cipher.getInstance("RSA/None/PKCS1Padding", CryptoHelper.SEC_PROV)
                phase = "conexión"
                val result = withTimeout(360000L) {
                    val steam = SteamClient(defaultScope = scope)
                    client = steam
                    withTimeout(45000L) {
                        runInterruptible { steam.connect() }
                        while (true) {
                            when (steam.waitForCallbackAsync()) {
                                is ConnectedCallback -> break
                                is DisconnectedCallback -> error("offline")
                            }
                        }
                    }
                    val approved = if (useGuard) {
                        phase = "inicio de sesión"
                        val details = AuthSessionDetails().apply {
                            deviceFriendlyName = "New Vegas Cloud Reader"
                            persistentSession = false
                            authenticator = guard
                        }
                        val submitted = CompletableDeferred<Unit>()
                        val session = try {
                            display {
                                label("Cuenta de Steam",21,amber)
                                label("Usa el nombre de cuenta, no el nombre público. Esta pantalla pertenece al lector experimental.",15)
                                val account = field("Nombre de cuenta",false)
                                val secret = field("Contraseña",true)
                                passwordBox = secret
                                action("Continuar") {
                                    if (account.text.isBlank() || secret.text.isEmpty()) {
                                        Toast.makeText(this@ReaderActivity,"Completa ambos campos.",Toast.LENGTH_SHORT).show()
                                    } else if (!submitted.isCompleted && work?.isActive == true) {
                                        details.username = account.text.toString().trim()
                                        details.password = secret.text.toString()
                                        account.text.clear()
                                        clearInput()
                                        display { label("Esperando la respuesta de Steam…") }
                                        submitted.complete(Unit)
                                    }
                                }
                            }
                            withTimeout(120000L) { submitted.await() }
                            withTimeout(30000L) {
                                steam.authentication.beginAuthSessionViaCredentials(details,scope).await()
                            }
                        } finally {
                            submitted.cancel()
                            details.password = null
                            details.username = null
                        }
                        phase = "Steam Guard"
                        withTimeout(180000L) { session.pollingWaitForResult(scope).await() }
                    } else {
                        phase = "QR"
                        val auth = steam.authentication.beginAuthSessionViaQR(AuthSessionDetails().apply {
                            deviceFriendlyName = "New Vegas Cloud Reader"
                            persistentSession = false
                        },scope).await()
                        fun showQr(url: String) {
                            val matrix = QRCodeWriter().encode(url, BarcodeFormat.QR_CODE, 600, 600)
                            val pixels = IntArray(360000) { if (matrix[it%600,it/600]) Color.BLACK else Color.WHITE }
                            val bmp = Bitmap.createBitmap(pixels,600,600,Bitmap.Config.RGB_565)
                            display {
                                label("Escanea con Steam Guard y confirma solo si reconoces el dispositivo.")
                                column.addView(ImageView(this@ReaderActivity).apply {
                                    setImageBitmap(bmp)
                                    isSaveEnabled = false
                                },LinearLayout.LayoutParams(-1,dp(280)))
                            }
                        }
                        showQr(auth.challengeUrl)
                        auth.challengeUrlChanged = IChallengeUrlChanged { next -> next?.let { showQr(it.challengeUrl) } }
                        val approved = auth.pollingWaitForResult(scope).await()
                        auth.challengeUrlChanged = null
                        approved
                    }
                    display { awaitingGuard = false; label("Consultando las partidas de New Vegas…") }
                    phase = "autorización"
                    checkNotNull(steam.getHandler<SteamUser>()).logOn(LogOnDetails().apply {
                        username = approved.accountName
                        accessToken = approved.refreshToken
                        shouldRememberPassword = false
                        machineName = "New Vegas Cloud Reader"
                    })
                    while (true) {
                        when (val msg = steam.waitForCallbackAsync()) {
                            is LoggedOnCallback -> {
                                check(msg.result == EResult.OK)
                                break
                            }
                            is DisconnectedCallback -> error("offline")
                        }
                    }
                    phase = "listado"
                    val list = checkNotNull(steam.getHandler<SteamCloud>()).getAppFileListChange(22380,0L,scope).await()
                    check(!list.isOnlyDelta && list.files.isNotEmpty())
                    val fmt = DateFormat.getDateTimeInstance(DateFormat.MEDIUM,DateFormat.SHORT)
                    list.files.filter { it.persistState.number == 0 && it.filename.endsWith(".fos",true) }
                        .sortedByDescending { it.timestamp }.map {
                            val name = it.filename.replace('\\','/').substringAfterLast('/').take(180)
                            name to (fmt.format(it.timestamp) + "   ·   " + String.format(Locale.US,"%.2f MiB",it.rawFileSize / 1048576.0))
                        }
                }
                display {
                    awaitingGuard = false
                    label("${result.size} partidas en Steam",21)
                    for ((name,desc) in result) {
                        label(name,16,amber)
                        label(desc,14)
                    }
                }
            } catch (_: TimeoutCancellationException) {
                display { label("Tiempo agotado durante la fase de $phase. Vuelve a intentarlo.") }
            } catch (_: CancellationException) {
                // The activity was hidden or cancelled.
            } catch (e: Exception) {
                display {
                    awaitingGuard = false
                    label(if (guard.codeRequired) "Steam solicita un código en lugar de la notificación. Esta prueba solo admite aprobación en la app. Usa la opción web o QR."
                        else "Falló la fase de $phase. Comprueba la red y Steam Guard. (${e.javaClass.simpleName})")
                }
            } catch (_: LinkageError) {
                display { label("JavaSteam no es compatible con este entorno durante la fase de $phase.") }
            } finally {
                scope.cancel()
                runCatching { client?.disconnect() }
            }
        }
    }
}
