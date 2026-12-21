// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'oauth_exchange_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OauthExchangeResponse400 _$OauthExchangeResponse400FromJson(
  Map<String, dynamic> json,
) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return OauthExchangeResponse400(
    statusCode: OauthExchangeResponse400._readStatusCode(json['status_code']),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        OauthExchangeResponse400._extras(json, 'additionalProperties') == null
        ? const {}
        : OauthExchangeResponse400._readExtras(
            OauthExchangeResponse400._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$OauthExchangeResponse400ToJson(
  OauthExchangeResponse400 instance,
) => <String, dynamic>{
  'status_code': ?OauthExchangeResponse400._writeStatusCode(
    instance.statusCode,
  ),
  'detail': instance.detail,
  'extra': ?instance.extra,
};
