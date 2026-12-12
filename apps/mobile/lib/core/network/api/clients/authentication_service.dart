// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, unused_import, invalid_annotation_target, unnecessary_import

import 'package:dio/dio.dart';
import 'package:retrofit/retrofit.dart';

import '../models/email_login_request.dart';
import '../models/o_auth_exchange_request.dart';
import '../models/passkey_authentication_options_request.dart';
import '../models/passkey_authentication_verify_request.dart';
import '../models/passkey_registration_verify_request.dart';
import '../models/provider.dart';
import '../models/refresh_token_request.dart';
import '../models/register_request.dart';
import '../models/token_response.dart';
import '../models/user_response.dart';

part 'authentication_service.g.dart';

@RestApi()
abstract class AuthenticationService {
  factory AuthenticationService(Dio dio, {String? baseUrl}) =
      _AuthenticationService;

  /// GetMe
  @GET('/api/auth/me')
  Future<UserResponse> getMe();

  /// Login
  @POST('/api/auth/login')
  Future<TokenResponse> login({@Body() required EmailLoginRequest body});

  /// Logout
  @POST('/api/auth/logout')
  Future<void> logout({@Body() required RefreshTokenRequest body});

  /// RefreshToken
  @POST('/api/auth/refresh')
  Future<TokenResponse> refreshToken({
    @Body() required RefreshTokenRequest body,
  });

  /// Register
  @POST('/api/auth/register')
  Future<TokenResponse> register({@Body() required RegisterRequest body});

  /// OauthAuthorize
  @GET('/api/auth/oauth/{provider}/authorize')
  Future<void> oauthAuthorize({
    @Path('provider') required Provider provider,
    @Query('redirect_uri') required String redirectUri,
    @Query('code_challenge') String? codeChallenge,
    @Query('code_challenge_method') String? codeChallengeMethod,
    @Query('return_to') String? returnTo = '/',
  });

  /// OauthCallback
  @GET('/api/auth/oauth/{provider}/callback')
  Future<void> oauthCallback({
    @Path('provider') required Provider provider,
    @Query('state') required String state,
    @Query('code') String? code,
    @Query('error') String? error,
  });

  /// OauthExchange
  @POST('/api/auth/oauth/exchange')
  Future<TokenResponse> oauthExchange({
    @Body() required OAuthExchangeRequest body,
  });

  /// PasskeyAuthenticationOptions
  @POST('/api/auth/passkeys/authenticate/options')
  Future<dynamic> passkeyAuthenticationOptions({
    @Body() required PasskeyAuthenticationOptionsRequest body,
  });

  /// PasskeyAuthenticationVerify
  @POST('/api/auth/passkeys/authenticate/verify')
  Future<TokenResponse> passkeyAuthenticationVerify({
    @Body() required PasskeyAuthenticationVerifyRequest body,
  });

  /// PasskeyRegistrationOptions
  @POST('/api/auth/passkeys/register/options')
  Future<dynamic> passkeyRegistrationOptions();

  /// PasskeyRegistrationVerify
  @POST('/api/auth/passkeys/register/verify')
  Future<void> passkeyRegistrationVerify({
    @Body() required PasskeyRegistrationVerifyRequest body,
  });
}
