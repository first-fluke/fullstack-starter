// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'token_response.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

TokenResponse _$TokenResponseFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['access_token', 'refresh_token'],
    disallowNullValues: const ['access_token', 'refresh_token', 'token_type'],
  );
  return TokenResponse(
    accessToken: json['access_token'] as String,
    refreshToken: json['refresh_token'] as String,
    tokenType: TokenResponse._presentValue(json, 'token_type') == null
        ? 'bearer'
        : TokenResponse._readTokenType(
            TokenResponse._presentValue(json, 'token_type') as Object,
          ),
    additionalProperties:
        TokenResponse._extras(json, 'additionalProperties') == null
        ? const {}
        : TokenResponse._readExtras(
            TokenResponse._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$TokenResponseToJson(TokenResponse instance) =>
    <String, dynamic>{
      'access_token': instance.accessToken,
      'refresh_token': instance.refreshToken,
      'token_type': ?TokenResponse._writeTokenType(instance.tokenType),
    };
