// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'service_status.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

ServiceStatus _$ServiceStatusFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['status'],
    disallowNullValues: const ['status'],
  );
  return ServiceStatus(
    status: ServiceStatus._readStatus(json['status']),
    latencyMs: json['latency_ms'] as num?,
    error: json['error'] as String?,
    additionalProperties:
        ServiceStatus._extras(json, 'additionalProperties') == null
        ? const {}
        : ServiceStatus._readExtras(
            ServiceStatus._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$ServiceStatusToJson(ServiceStatus instance) =>
    <String, dynamic>{
      'status': ?ServiceStatus._writeStatus(instance.status),
      'latency_ms': ?instance.latencyMs,
      'error': ?instance.error,
    };
