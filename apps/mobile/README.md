# Mobile authentication setup

The Flutter app supports email/password, Google/GitHub/Facebook OAuth with an app-bound S256 PKCE exchange, and native Android/iOS passkeys.

## OAuth callback

The committed Android manifest registers `com.linusu.flutter_web_auth_2.CallbackActivity` for `fullstackstarter://auth/callback`. iOS uses `ASWebAuthenticationSession` for the same custom scheme without an extra URL type.

Add the callback URI to the API configuration:

```env
OAUTH_ALLOWED_MOBILE_REDIRECT_URIS=["fullstackstarter://auth/callback"]
```

## Native passkeys

Passkeys require a real HTTPS relying-party domain. Set the same hostname in the API and in `ios/Flutter/Auth.xcconfig`:

```env
WEBAUTHN_RP_ID=example.com
WEBAUTHN_ORIGINS=["https://example.com"]
```

```xcconfig
WEBAUTHN_RP_ID = example.com
```

### Android

Android Credential Manager requires API 28 or later. Add every debug, release, and Play App Signing SHA-256 certificate fingerprint to both the API and Web deployment environments:

```env
WEBAUTHN_ANDROID_SHA256_CERT_FINGERPRINTS=["AA:BB:..."]
MOBILE_ANDROID_PACKAGE_NAME=com.example.mobile
MOBILE_ANDROID_SHA256_CERT_FINGERPRINTS=AA:BB:...
```

The API derives and permits the corresponding `android:apk-key-hash:` origins. The Web app serves Digital Asset Links at `/.well-known/assetlinks.json`.

### iOS

Select the application signing team and enable the Associated Domains capability for the App ID. `Runner.entitlements` already contains `webcredentials:$(WEBAUTHN_RP_ID)`. Configure the full application identifier on the Web deployment:

```env
MOBILE_APPLE_APP_IDS=ABCDE12345.com.example.mobile
```

The Web app serves AASA at `/.well-known/apple-app-site-association`.

## Android release signing

Release builds are signed with the key named in `android/key.properties`, which Git ignores. Create an upload keystore as in [Sign the app](https://docs.flutter.dev/deployment/android#sign-the-app), then add:

```properties
storePassword=...
keyPassword=...
keyAlias=upload
storeFile=/absolute/path/to/upload-keystore.jks
```

Without this file the release APK or App Bundle is built unsigned: it cannot be installed on a device, run with `flutter run --release`, or uploaded to Firebase App Distribution or Google Play.

The `Deploy to Firebase` job in `.github/workflows/deploy-mobile.yml` writes this file and the keystore from these GitHub secrets, and fails if any is missing. Set them on the repository or its `staging` environment:

| Secret | Value |
|--------|-------|
| `ANDROID_KEYSTORE_BASE64` | The keystore file, Base64-encoded (`base64 < upload-keystore.jks`) |
| `ANDROID_KEYSTORE_PASSWORD` | `storePassword` |
| `ANDROID_KEY_ALIAS` | `keyAlias` |
| `ANDROID_KEY_PASSWORD` | `keyPassword` |

The `Build Android` job needs none of them; its APK artifact is unsigned.

## Runtime configuration

Set `APP_ENV` and `APP_BASE_URL` in `.env.local` or in the process environment. Varlock validates them before running Flutter, and the wrapper passes them as Dart defines:

```sh
APP_ENV=staging APP_BASE_URL=https://api.example.com mise //apps/mobile:dev
APP_ENV=prod APP_BASE_URL=https://api.example.com mise //apps/mobile:build -- apk
```


Run local Fastlane release lanes from this directory with `bun x --no-install varlock run --inject vars -- bundle exec fastlane <platform> <lane>`. Signing and distribution settings are listed in [the mobile schema](.env.schema).
