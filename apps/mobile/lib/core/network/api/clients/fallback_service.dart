// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, unused_import, invalid_annotation_target, unnecessary_import

import 'package:dio/dio.dart';
import 'package:retrofit/retrofit.dart';

import '../models/health_response.dart';

part 'fallback_service.g.dart';

@RestApi()
abstract class FallbackService {
  factory FallbackService(Dio dio, {String? baseUrl}) = _FallbackService;

  /// HealthCheck
  @GET('/health')
  Future<HealthResponse> healthCheck();

  /// LivenessCheck
  @GET('/health/live')
  Future<Map<String, String>> livenessCheck();

  /// ReadinessCheck
  @GET('/health/ready')
  Future<Map<String, String>> readinessCheck();
}
