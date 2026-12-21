// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'health_response.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

HealthResponse _$HealthResponseFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['status', 'services'],
    disallowNullValues: const ['status', 'services', 'version'],
  );
  return HealthResponse(
    status: HealthResponse._readStatus(json['status']),
    services: (json['services'] as Map<String, dynamic>).map(
      (k, e) => MapEntry(k, ServiceStatus.fromJson(e as Map<String, dynamic>)),
    ),
    version: HealthResponse._presentValue(json, 'version') == null
        ? '0.1.0'
        : HealthResponse._readVersion(
            HealthResponse._presentValue(json, 'version') as Object,
          ),
    additionalProperties:
        HealthResponse._extras(json, 'additionalProperties') == null
        ? const {}
        : HealthResponse._readExtras(
            HealthResponse._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$HealthResponseToJson(HealthResponse instance) =>
    <String, dynamic>{
      'status': ?HealthResponse._writeStatus(instance.status),
      'services': instance.services.map((k, e) => MapEntry(k, e.toJson())),
      'version': ?HealthResponse._writeVersion(instance.version),
    };
