// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'o_auth_exchange_request.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_OAuthExchangeRequest _$OAuthExchangeRequestFromJson(
  Map<String, dynamic> json,
) => _OAuthExchangeRequest(
  code: json['code'] as String,
  codeVerifier: json['code_verifier'] as String?,
);

Map<String, dynamic> _$OAuthExchangeRequestToJson(
  _OAuthExchangeRequest instance,
) => <String, dynamic>{
  'code': instance.code,
  'code_verifier': instance.codeVerifier,
};
