plugins {
    id("com.android.application")
}

// Adresse du site CANAAN ouverte par l'application (voir gradle.properties).
val canaanHost = providers.gradleProperty("canaanHost").get().trim().lowercase()
require(Regex("^[a-z0-9-]+(\\.[a-z0-9-]+)+$").matches(canaanHost)) {
    "Adresse du site invalide : renseignez canaanHost dans gradle.properties (exemple : canaan.lovable.app)."
}
val startPath = providers.gradleProperty("canaanStartPath").getOrElse("/")
val launchUrl = "https://$canaanHost$startPath"

android {
    namespace = "bf.canaan.app"
    compileSdk = 36

    defaultConfig {
        applicationId = "bf.canaan.app"
        minSdk = 23
        // Android 16 : la version exigée depuis le 31 août 2026 ; Play Protect ne bloque plus l'installation.
        targetSdk = 36
        versionCode = providers.gradleProperty("versionCode").getOrElse("1").toInt()
        versionName = providers.gradleProperty("versionName").getOrElse("1.0.0")

        manifestPlaceholders["hostName"] = canaanHost
        manifestPlaceholders["launchUrl"] = launchUrl
        resValue("string", "webManifestUrl", "https://$canaanHost/manifest.webmanifest")
        // Lien vérifié avec le site (fichier /.well-known/assetlinks.json) : plein écran, sans barre d'adresse.
        resValue(
            "string",
            "assetStatements",
            """[{ \"relation\": [\"delegate_permission/common.handle_all_urls\"], \"target\": { \"namespace\": \"web\", \"site\": \"https://$canaanHost\" } }]""",
        )
    }

    signingConfigs {
        create("release") {
            // Clé fournie par la construction GitHub (secret du dépôt), jamais enregistrée dans le code.
            val path = System.getenv("CANAAN_KEYSTORE_FILE")
            if (!path.isNullOrBlank()) {
                storeFile = file(path)
                storeType = "pkcs12"
                storePassword = System.getenv("CANAAN_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("CANAAN_KEY_ALIAS") ?: "canaan"
                keyPassword = System.getenv("CANAAN_KEYSTORE_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.getByName("release")
        }
    }

    buildFeatures {
        resValues = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    lint {
        abortOnError = false
        checkReleaseBuilds = false
    }
}

dependencies {
    // Bibliothèque officielle de Google pour les applications web installables (Trusted Web Activity).
    // 2.7.3 est la dernière version qui accepte Android 6 (minSdk 23) : à partir de 2.7.4, il faut Android 7.
    implementation("com.google.androidbrowserhelper:androidbrowserhelper:2.7.3")
    // Position du client pour le livreur : Android la demande au nom de CANAAN (DelegationService).
    implementation("com.google.androidbrowserhelper:locationdelegation:1.1.2")
}
