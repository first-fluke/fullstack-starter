// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'user_response.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

UserResponse _$UserResponseFromJson(Map<String, dynamic> json) {
  $checkKeys(
    json,
    requiredKeys: const ['id', 'email', 'created_at', 'updated_at'],
    disallowNullValues: const [
      'id',
      'email',
      'created_at',
      'updated_at',
      'email_verified',
    ],
  );
  return UserResponse(
    id: json['id'] as String,
    email: json['email'] as String,
    createdAt: UserResponse._readCreatedAt(json['created_at']),
    updatedAt: UserResponse._readUpdatedAt(json['updated_at']),
    name: json['name'] as String?,
    image: json['image'] as String?,
    emailVerified: UserResponse._presentValue(json, 'email_verified') == null
        ? false
        : UserResponse._readEmailVerified(
            UserResponse._presentValue(json, 'email_verified') as Object,
          ),
    additionalProperties:
        UserResponse._extras(json, 'additionalProperties') == null
        ? const {}
        : UserResponse._readExtras(
            UserResponse._extras(json, 'additionalProperties'),
          ),
  );
}

Map<String, dynamic> _$UserResponseToJson(
  UserResponse instance,
) => <String, dynamic>{
  'id': instance.id,
  'email': instance.email,
  'created_at': ?UserResponse._writeCreatedAt(instance.createdAt),
  'updated_at': ?UserResponse._writeUpdatedAt(instance.updatedAt),
  'name': ?instance.name,
  'image': ?instance.image,
  'email_verified': ?UserResponse._writeEmailVerified(instance.emailVerified),
};
