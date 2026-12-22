import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_web_auth_2_platform_interface/flutter_web_auth_2_platform_interface.dart';
import 'package:mobile/core/auth/auth_state.dart';
import 'package:mobile/core/auth/providers.dart';
import 'package:mobile/core/auth/token_storage.dart';
import 'package:mobile/core/network/api/authentication/authentication_client.dart';
import 'package:mobile/core/network/api/authentication/models/passkey_authentication_options_request.dart';
import 'package:mobile/core/network/api/authentication/models/passkey_authentication_verify_request.dart';
import 'package:mobile/core/network/api/authentication/models/passkey_registration_verify_request.dart';
import 'package:mobile/core/network/api/authentication/models/refresh_token_request.dart';
import 'package:mobile/core/network/api/authentication/models/token_response.dart';
import 'package:mocktail/mocktail.dart';
import 'package:passkeys/authenticator.dart';
import 'package:passkeys/types.dart';

// ---------------------------------------------------------------------------
// Mocks
// ---------------------------------------------------------------------------

class _MockTokenStorage extends Mock implements TokenStorage;

class _MockAuthenticationClient extends Mock implements AuthenticationClient;

class _MockPasskeyAuthenticator extends Mock implements PasskeyAuthenticator;

/// Answers like a provider consent screen the user turned down.
class _RefusingWebAuth extends FlutterWebAuth2Platform {
  @override
  Future<String> authenticate({
    required String url,
    required String callbackUrlScheme,
    required Map<String, dynamic> options,
  }) async => 'fullstackstarter://auth/callback?error=access_denied';
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

/// Builds a [ProviderContainer] with the token storage, auth service and
/// passkey authenticator overridden by mocks.
({
  ProviderContainer container,
  _MockTokenStorage storage,
  _MockAuthenticationClient authService,
  _MockPasskeyAuthenticator passkeys,
})
_buildContainer() {
  final storage = _MockTokenStorage();
  final authService = _MockAuthenticationClient();
  final passkeys = _MockPasskeyAuthenticator();

  final container = ProviderContainer(
    overrides: [
      tokenStorageProvider.overrideWithValue(storage),
      authServiceProvider.overrideWithValue(authService),
      passkeyAuthenticatorProvider.overrideWithValue(passkeys),
    ],
  );

  return (
    container: container,
    storage: storage,
    authService: authService,
    passkeys: passkeys,
  );
}

Map<String, Object?> _registrationOptions() => {
  'ceremony_id': 'registration-ceremony-id-000000000000',
  'public_key': <String, dynamic>{
    'challenge': 'AQID',
    'rp': {'id': 'example.com', 'name': 'Fullstack Starter'},
    'user': {'id': 'dXNlcg', 'name': 'user@example.com', 'displayName': 'User'},
    'excludeCredentials': <Object?>[],
    'pubKeyCredParams': [
      {'type': 'public-key', 'alg': -7},
    ],
    'authenticatorSelection': {
      'requireResidentKey': false,
      'residentKey': 'preferred',
      'userVerification': 'required',
    },
    'attestation': 'none',
  },
};

Map<String, Object?> _authenticationOptions() => {
  'ceremony_id': 'authentication-ceremony-id-0000000000',
  'public_key': <String, dynamic>{
    'challenge': 'AQID',
    'rpId': 'example.com',
    'allowCredentials': [
      {'type': 'public-key', 'id': 'Y3JlZA', 'transports': <String>[]},
    ],
    'userVerification': 'required',
  },
};

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() {
    registerFallbackValue(const RefreshTokenRequest(refreshToken: 'fallback'));
    registerFallbackValue(
      const PasskeyRegistrationVerifyRequest(ceremonyId: '', credential: {}),
    );
    registerFallbackValue(const PasskeyAuthenticationOptionsRequest(email: ''));
    registerFallbackValue(
      const PasskeyAuthenticationVerifyRequest(ceremonyId: '', credential: {}),
    );
    registerFallbackValue(
      RegisterRequestType.fromJson(
        _registrationOptions()['public_key']! as Map<String, dynamic>,
      ),
    );
    registerFallbackValue(
      AuthenticateRequestType.fromJson(
        _authenticationOptions()['public_key']! as Map<String, dynamic>,
      ),
    );
  });

  group('AuthNotifier', () {
    group('build — session restoration', () {
      test(
        'restores Authenticated state when tokens exist in storage',
        () async {
          final (:container, :storage, authService: _, passkeys: _) =
              _buildContainer();
          addTearDown(container.dispose);

          when(storage.getAccessToken).thenAnswer((_) async => 'at');
          when(storage.getRefreshToken).thenAnswer((_) async => 'rt');

          final state = await container.read(authStateProvider.future);

          expect(state, isA<Authenticated>());
          final auth = state as Authenticated;
          expect(auth.accessToken, equals('at'));
          expect(auth.refreshToken, equals('rt'));
        },
      );

      test('resolves to Unauthenticated when no tokens are stored', () async {
        final (:container, :storage, authService: _, passkeys: _) =
            _buildContainer();
        addTearDown(container.dispose);

        when(storage.getAccessToken).thenAnswer((_) async => null);
        when(storage.getRefreshToken).thenAnswer((_) async => null);

        final state = await container.read(authStateProvider.future);

        expect(state, isA<Unauthenticated>());
      });
    });

    group('login', () {
      test('saves tokens and transitions to Authenticated', () async {
        final (:container, :storage, authService: _, passkeys: _) =
            _buildContainer();
        addTearDown(container.dispose);

        // Initial state: unauthenticated.
        when(storage.getAccessToken).thenAnswer((_) async => null);
        when(storage.getRefreshToken).thenAnswer((_) async => null);
        when(() => storage.saveTokens('new_at', 'new_rt'))
            .thenAnswer((_) async {});

        // Await build.
        await container.read(authStateProvider.future);

        // Perform login.
        await container
            .read(authStateProvider.notifier)
            .login(accessToken: 'new_at', refreshToken: 'new_rt');

        verify(() => storage.saveTokens('new_at', 'new_rt')).called(1);

        final state = container.read(authStateProvider).value;
        expect(state, isA<Authenticated>());
        final auth = state! as Authenticated;
        expect(auth.accessToken, equals('new_at'));
      });
    });

    group('logout', () {
      test('clears tokens and transitions to Unauthenticated', () async {
        final (:container, :storage, :authService, passkeys: _) =
            _buildContainer();
        addTearDown(container.dispose);

        // Initial state: authenticated.
        when(storage.getAccessToken).thenAnswer((_) async => 'at');
        when(storage.getRefreshToken).thenAnswer((_) async => 'rt');
        when(() => authService.logout(body: any(named: 'body')))
            .thenAnswer((_) async {});
        when(storage.clearTokens).thenAnswer((_) async {});

        await container.read(authStateProvider.future);

        await container.read(authStateProvider.notifier).logout();

        verify(storage.clearTokens).called(1);

        final state = container.read(authStateProvider).value;
        expect(state, isA<Unauthenticated>());
      });

      test('clears tokens even when server logout call throws', () async {
        final (:container, :storage, :authService, passkeys: _) =
            _buildContainer();
        addTearDown(container.dispose);

        when(storage.getAccessToken).thenAnswer((_) async => 'at');
        when(storage.getRefreshToken).thenAnswer((_) async => 'rt');
        when(() => authService.logout(body: any(named: 'body')))
            .thenThrow(Exception('network error'));
        when(storage.clearTokens).thenAnswer((_) async {});

        await container.read(authStateProvider.future);

        await container.read(authStateProvider.notifier).logout();

        verify(storage.clearTokens).called(1);
        final state = container.read(authStateProvider).value;
        expect(state, isA<Unauthenticated>());
      });
    });

    group('OAuth', () {
      test('a refused sign-in ends in an error instead of loading', () async {
        final (:container, :storage, authService: _, passkeys: _) =
            _buildContainer();
        addTearDown(container.dispose);
        FlutterWebAuth2Platform.instance = _RefusingWebAuth();

        when(storage.getAccessToken).thenAnswer((_) async => null);
        when(storage.getRefreshToken).thenAnswer((_) async => null);
        await container.read(authStateProvider.future);

        await expectLater(
          container
              .read(authStateProvider.notifier)
              .loginWithOAuth(OAuthProvider.google),
          throwsA(isA<FormatException>()),
        );

        final state = container.read(authStateProvider);
        expect(state.isLoading, isFalse);
        expect(state.hasError, isTrue);
      });
    });

    group('passkeys', () {
      test(
        'registers a native passkey for the authenticated account',
        () async {
          final (:container, :storage, :authService, :passkeys) =
              _buildContainer();
          addTearDown(container.dispose);

          when(storage.getAccessToken).thenAnswer((_) async => 'at');
          when(storage.getRefreshToken).thenAnswer((_) async => 'rt');
          when(authService.passkeyRegistrationOptions)
              .thenAnswer((_) async => _registrationOptions());
          when(() => passkeys.register(any())).thenAnswer(
            (_) async => const RegisterResponseType(
              id: 'credential-id',
              rawId: 'credential-id',
              clientDataJSON: 'client-data',
              attestationObject: 'attestation',
              transports: ['internal'],
            ),
          );
          when(
            () =>
                authService.passkeyRegistrationVerify(body: any(named: 'body')),
          ).thenAnswer((_) async {});

          await container.read(authStateProvider.future);
          await container.read(authStateProvider.notifier).registerPasskey();

          verify(() => passkeys.register(any())).called(1);
          final body =
              verify(
                    () => authService.passkeyRegistrationVerify(
                      body: captureAny(named: 'body'),
                    ),
                  ).captured.single
                  as PasskeyRegistrationVerifyRequest;
          expect(body.ceremonyId, _registrationOptions()['ceremony_id']);
          expect(body.credential['id'], 'credential-id');
          expect(container.read(authStateProvider).value, isA<Authenticated>());
        },
      );

      test('authenticates with a native passkey and stores tokens', () async {
        final (:container, :storage, :authService, :passkeys) =
            _buildContainer();
        addTearDown(container.dispose);

        when(storage.getAccessToken).thenAnswer((_) async => null);
        when(storage.getRefreshToken).thenAnswer((_) async => null);
        when(() => storage.saveTokens('passkey-at', 'passkey-rt'))
            .thenAnswer((_) async {});
        when(
          () => authService.passkeyAuthenticationOptions(
            body: any(named: 'body'),
          ),
        ).thenAnswer((_) async => _authenticationOptions());
        when(() => passkeys.authenticate(any())).thenAnswer(
          (_) async => const AuthenticateResponseType(
            id: 'credential-id',
            rawId: 'credential-id',
            clientDataJSON: 'client-data',
            authenticatorData: 'authenticator-data',
            signature: 'signature',
            userHandle: 'user-handle',
          ),
        );
        when(
          () =>
              authService.passkeyAuthenticationVerify(body: any(named: 'body')),
        ).thenAnswer(
          (_) async => const TokenResponse(
            accessToken: 'passkey-at',
            refreshToken: 'passkey-rt',
          ),
        );

        await container.read(authStateProvider.future);
        await container
            .read(authStateProvider.notifier)
            .loginWithPasskey('user@example.com');

        final options =
            verify(
                  () => authService.passkeyAuthenticationOptions(
                    body: captureAny(named: 'body'),
                  ),
                ).captured.single
                as PasskeyAuthenticationOptionsRequest;
        expect(options.email, 'user@example.com');
        verify(() => passkeys.authenticate(any())).called(1);
        verify(() => storage.saveTokens('passkey-at', 'passkey-rt')).called(1);
        expect(container.read(authStateProvider).value, isA<Authenticated>());
      });
    });
  });
}
