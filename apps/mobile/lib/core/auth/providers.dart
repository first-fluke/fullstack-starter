import 'dart:convert';
import 'dart:math';

import 'package:crypto/crypto.dart';
import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_web_auth_2/flutter_web_auth_2.dart';
import 'package:mobile/core/auth/auth_state.dart';
import 'package:mobile/core/auth/token_storage.dart';
import 'package:mobile/core/config/app_env.dart';
import 'package:mobile/core/network/api/api_client.dart' as generated;
import 'package:mobile/core/network/api/authentication/authentication_client.dart';
import 'package:mobile/core/network/api/authentication/models/email_login_request.dart';
import 'package:mobile/core/network/api/authentication/models/o_auth_exchange_request.dart';
import 'package:mobile/core/network/api/authentication/models/passkey_authentication_options_request.dart';
import 'package:mobile/core/network/api/authentication/models/passkey_authentication_verify_request.dart';
import 'package:mobile/core/network/api/authentication/models/passkey_registration_verify_request.dart';
import 'package:mobile/core/network/api/authentication/models/refresh_token_request.dart';
import 'package:mobile/core/network/api/authentication/models/token_response.dart';
import 'package:mobile/core/network/auth_interceptor.dart';
import 'package:passkeys/authenticator.dart';
import 'package:passkeys/types.dart';

// Re-export tokenStorageProvider so callers can import from one place.
export 'token_storage.dart' show tokenStorageProvider;

/// OAuth providers supported by the backend PKCE broker.
enum OAuthProvider {
  /// Google OpenID Connect.
  google,

  /// GitHub OAuth.
  github,

  /// Facebook Login.
  facebook,
}

const _oauthCallbackUri = 'fullstackstarter://auth/callback';

/// Native platform authenticator used for WebAuthn ceremonies.
final passkeyAuthenticatorProvider = Provider<PasskeyAuthenticator>(
  (ref) => PasskeyAuthenticator(),
  name: 'passkeyAuthenticatorProvider',
);

({String ceremonyId, Map<String, dynamic> publicKey}) _parsePasskeyOptions(
  Map<String, Object?> data,
) {
  if (data case {
    'ceremony_id': final String ceremonyId,
    'public_key': final Map<String, dynamic> publicKey,
  }) {
    return (ceremonyId: ceremonyId, publicKey: publicKey);
  }
  throw const FormatException('Passkey options response is malformed');
}

String _base64UrlNoPadding(List<int> bytes) =>
    base64Url.encode(bytes).replaceAll('=', '');

/// Builds the backend URL that starts an OAuth Authorization Code + PKCE flow.
Uri buildOAuthAuthorizationUri(
  String baseUrl,
  OAuthProvider provider, {
  required String codeChallenge,
}) {
  return Uri.parse('$baseUrl/api/auth/oauth/${provider.name}/authorize')
      .replace(
        queryParameters: {
          'redirect_uri': _oauthCallbackUri,
          'return_to': '/',
          'code_challenge': codeChallenge,
          'code_challenge_method': 'S256',
        },
      );
}

Dio _createDio() => Dio(
  BaseOptions(
    baseUrl: AppEnv.current.baseUrl,
    connectTimeout: const Duration(seconds: 30),
    receiveTimeout: const Duration(seconds: 30),
  ),
);

/// Provides the Dio instance shared by the generated [generated.ApiClient].
///
/// Adds [AuthInterceptor] so every request carries a Bearer token and a 401 is
/// refreshed transparently. When the refresh fails the interceptor clears the
/// tokens and `onLogout` tells [authStateProvider], so the router redirects.
final authenticatedDioProvider = Provider<Dio>((ref) {
  // Without the interceptor, so a 401 on the refresh call cannot loop.
  final plainDio = _createDio();
  return _createDio()
    ..interceptors.add(
      AuthInterceptor(
        tokenStorage: ref.watch(tokenStorageProvider),
        authService: AuthenticationClient(plainDio),
        onLogout: () =>
            ref.read(authStateProvider.notifier).forceUnauthenticated(),
        retryDio: plainDio,
      ),
    );
}, name: 'authenticatedDioProvider');

/// Provider for the generated [generated.ApiClient] with auth support.
final apiClientProvider = Provider<generated.ApiClient>(
  (ref) => generated.ApiClient(ref.watch(authenticatedDioProvider)),
  name: 'apiClientProvider',
);

/// Provider for [AuthenticationClient] using the authenticated client.
final authServiceProvider = Provider<AuthenticationClient>(
  (ref) => ref.watch(apiClientProvider).authentication,
  name: 'authServiceProvider',
);

/// {@template auth_notifier}
/// AsyncNotifier that manages the authentication lifecycle.
/// {@endtemplate}
class AuthNotifier extends AsyncNotifier<AuthState> {
  @override
  Future<AuthState> build() async {
    final storage = ref.watch(tokenStorageProvider);
    final accessToken = await storage.getAccessToken();
    final refreshToken = await storage.getRefreshToken();

    if (accessToken != null && refreshToken != null) {
      return AuthState.authenticated(
        accessToken: accessToken,
        refreshToken: refreshToken,
      );
    }

    return const AuthState.unauthenticated();
  }

  /// Saves tokens and transitions to [Authenticated].
  Future<void> login({
    required String accessToken,
    required String refreshToken,
  }) async {
    final storage = ref.read(tokenStorageProvider);
    await storage.saveTokens(accessToken, refreshToken);
    state = AsyncData(
      AuthState.authenticated(
        accessToken: accessToken,
        refreshToken: refreshToken,
      ),
    );
  }

  /// Shows loading while [action] runs and exposes its failure as the state.
  Future<void> _run(
    Future<void> Function(AuthenticationClient api) action,
  ) async {
    state = const AsyncLoading();
    try {
      await action(ref.read(authServiceProvider));
    } on Exception catch (error, stackTrace) {
      state = AsyncError(error, stackTrace);
      rethrow;
    }
  }

  Future<void> _loginWith(TokenResponse tokens) =>
      login(accessToken: tokens.accessToken, refreshToken: tokens.refreshToken);

  /// Opens the system authentication session and exchanges its one-time code.
  Future<void> loginWithOAuth(OAuthProvider provider) => _run((api) async {
    final random = Random.secure();
    final codeVerifier = _base64UrlNoPadding(
      List<int>.generate(64, (_) => random.nextInt(256)),
    );
    final authorizationUri = buildOAuthAuthorizationUri(
      AppEnv.current.baseUrl,
      provider,
      codeChallenge: _base64UrlNoPadding(
        sha256.convert(utf8.encode(codeVerifier)).bytes,
      ),
    );
    final callback = await FlutterWebAuth2.authenticate(
      url: authorizationUri.toString(),
      callbackUrlScheme: 'fullstackstarter',
    );
    final code = Uri.parse(callback).queryParameters['code'];
    if (code == null || code.isEmpty) {
      throw const FormatException('OAuth callback has no exchange code');
    }
    await _loginWith(
      await api.oauthExchange(
        body: OAuthExchangeRequest(code: code, codeVerifier: codeVerifier),
      ),
    );
  });

  /// Verifies an email/password pair and stores the returned tokens.
  Future<void> loginWithEmail(String email, String password) => _run(
    (api) async => await _loginWith(
      await api.login(
        body: EmailLoginRequest(email: email, password: password),
      ),
    ),
  );

  /// Creates a passkey for the currently authenticated account.
  Future<void> registerPasskey() {
    final authenticatedState = state;
    return _run((api) async {
      final options = _parsePasskeyOptions(
        await api.passkeyRegistrationOptions(),
      );
      final credential = await ref
          .read(passkeyAuthenticatorProvider)
          .register(RegisterRequestType.fromJson(options.publicKey));
      await api.passkeyRegistrationVerify(
        body: PasskeyRegistrationVerifyRequest(
          ceremonyId: options.ceremonyId,
          credential: credential.toJson(),
        ),
      );
      state = authenticatedState;
    });
  }

  /// Signs in using a native passkey associated with [email].
  Future<void> loginWithPasskey(String email) => _run((api) async {
    final options = _parsePasskeyOptions(
      await api.passkeyAuthenticationOptions(
        body: PasskeyAuthenticationOptionsRequest(email: email),
      ),
    );
    final credential = await ref
        .read(passkeyAuthenticatorProvider)
        .authenticate(AuthenticateRequestType.fromJson(options.publicKey));
    await _loginWith(
      await api.passkeyAuthenticationVerify(
        body: PasskeyAuthenticationVerifyRequest(
          ceremonyId: options.ceremonyId,
          credential: credential.toJson(),
        ),
      ),
    );
  });

  /// Clears tokens and transitions to [Unauthenticated].
  Future<void> logout() async {
    final storage = ref.read(tokenStorageProvider);
    try {
      final refreshToken = await storage.getRefreshToken();
      if (refreshToken != null) {
        await ref
            .read(authServiceProvider)
            .logout(body: RefreshTokenRequest(refreshToken: refreshToken));
      }
    } on Exception {
      // Best-effort server-side logout; always clear local tokens.
    }
    await storage.clearTokens();
    forceUnauthenticated();
  }

  /// Immediately marks the session as unauthenticated without a server call.
  ///
  /// Called by [AuthInterceptor] when a token refresh fails.
  void forceUnauthenticated() {
    state = const AsyncData(AuthState.unauthenticated());
  }
}

/// Provider for the authentication state.
final authStateProvider = AsyncNotifierProvider<AuthNotifier, AuthState>(
  AuthNotifier.new,
);
