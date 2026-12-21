// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'oauth_authorize_response400.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

OauthAuthorizeResponse400 _$OauthAuthorizeResponse400FromJson(
  Map<String, dynamic> json,
) {
  $checkKeys(
    json,
    requiredKeys: const ['status_code', 'detail'],
    disallowNullValues: const ['status_code', 'detail', 'extra'],
  );
  return OauthAuthorizeResponse400(
    statusCode: OauthAuthorizeResponse400._readStatusCode(json['status_code']),
    detail: json['detail'] as String,
    extra: json['extra'] as Map<String, dynamic>?,
    additionalProperties:
        OauthAuthorizeResponse400._extras(json, 'additionalProperties') == null
        ? const {}
        : OauthAuthorizeResponse400._readExtras(
            OauthAuthorizeResponse400._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$OauthAuthorizeResponse400ToJson(
  OauthAuthorizeResponse400 instance,
) => <String, dynamic>{
  'status_code': ?OauthAuthorizeResponse400._writeStatusCode(
    instance.statusCode,
  ),
  'detail': instance.detail,
  'extra': ?instance.extra,
};
