// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'o_auth_exchange_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OAuthExchangeRequest _$OAuthExchangeRequestFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['code'],
    disallowNullValues: const ['code'],
  );
  return OAuthExchangeRequest(
    code: json['code'] as String,
    codeVerifier: json['code_verifier'] as String?,
    additionalProperties:
        OAuthExchangeRequest._extras(json, 'additionalProperties') == null
        ? const {}
        : OAuthExchangeRequest._readExtras(
            OAuthExchangeRequest._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$OAuthExchangeRequestToJson(
  OAuthExchangeRequest instance,
) => <String, dynamic>{
  'code': instance.code,
  'code_verifier': ?instance.codeVerifier,
};
