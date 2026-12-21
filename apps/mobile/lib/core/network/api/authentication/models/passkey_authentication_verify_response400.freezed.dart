// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'passkey_authentication_verify_response400.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$PasskeyAuthenticationVerifyResponse400 {


/// Create a copy of PasskeyAuthenticationVerifyResponse400
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$PasskeyAuthenticationVerifyResponse400CopyWith<PasskeyAuthenticationVerifyResponse400> get copyWith => _$PasskeyAuthenticationVerifyResponse400CopyWithImpl<PasskeyAuthenticationVerifyResponse400>(this as PasskeyAuthenticationVerifyResponse400, _$identity);



@override
bool operator ==(Object other) {
  final _this = this as PasskeyAuthenticationVerifyResponse400;
  return identical(this, other) || (other.runtimeType == runtimeType&&other is PasskeyAuthenticationVerifyResponse400&&(identical(other.statusCode, _this.statusCode) || other.statusCode == _this.statusCode)&&(identical(other.detail, _this.detail) || other.detail == _this.detail)&&const DeepCollectionEquality().equals(other.extra, _this.extra)&&const DeepCollectionEquality().equals(other.additionalProperties, _this.additionalProperties));
}


@override
int get hashCode {
  final _this = this as PasskeyAuthenticationVerifyResponse400;
  return Object.hash(runtimeType,_this.statusCode,_this.detail,const DeepCollectionEquality().hash(_this.extra),const DeepCollectionEquality().hash(_this.additionalProperties));
}

@override
String toString() {
  final _this = this as PasskeyAuthenticationVerifyResponse400;
  return 'PasskeyAuthenticationVerifyResponse400(statusCode: ${_this.statusCode}, detail: ${_this.detail}, extra: ${_this.extra}, additionalProperties: ${_this.additionalProperties})';
}


}

/// @nodoc
abstract mixin class $PasskeyAuthenticationVerifyResponse400CopyWith<$Res>  {
  factory $PasskeyAuthenticationVerifyResponse400CopyWith(PasskeyAuthenticationVerifyResponse400 value, $Res Function(PasskeyAuthenticationVerifyResponse400) _then) = _$PasskeyAuthenticationVerifyResponse400CopyWithImpl;
@useResult
$Res call({
@JsonKey(name: 'status_code', required: true, disallowNullValue: true, fromJson: PasskeyAuthenticationVerifyResponse400._readStatusCode, toJson: PasskeyAuthenticationVerifyResponse400._writeStatusCode) int statusCode,@JsonKey(required: true, disallowNullValue: true) String detail,@JsonKey(disallowNullValue: true, includeIfNull: false) Map<String, Object?>? extra,@JsonKey(readValue: PasskeyAuthenticationVerifyResponse400._extras, fromJson: PasskeyAuthenticationVerifyResponse400._readExtras, includeToJson: false) Map<String, Object?> additionalProperties
});




}
/// @nodoc
class _$PasskeyAuthenticationVerifyResponse400CopyWithImpl<$Res>
    implements $PasskeyAuthenticationVerifyResponse400CopyWith<$Res> {
  _$PasskeyAuthenticationVerifyResponse400CopyWithImpl(this._self, this._then);

  final PasskeyAuthenticationVerifyResponse400 _self;
  final $Res Function(PasskeyAuthenticationVerifyResponse400) _then;

/// Create a copy of PasskeyAuthenticationVerifyResponse400
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? statusCode = null,Object? detail = null,Object? extra = freezed,Object? additionalProperties = null,}) {
  return _then(PasskeyAuthenticationVerifyResponse400(
statusCode: null == statusCode ? _self.statusCode : statusCode // ignore: cast_nullable_to_non_nullable
as int,detail: null == detail ? _self.detail : detail // ignore: cast_nullable_to_non_nullable
as String,extra: freezed == extra ? _self.extra : extra // ignore: cast_nullable_to_non_nullable
as Map<String, Object?>?,additionalProperties: null == additionalProperties ? _self.additionalProperties : additionalProperties // ignore: cast_nullable_to_non_nullable
as Map<String, Object?>,
  ));
}

}


/// Adds pattern-matching-related methods to [PasskeyAuthenticationVerifyResponse400].
extension PasskeyAuthenticationVerifyResponse400Patterns on PasskeyAuthenticationVerifyResponse400 {
/// A variant of `map` that fallback to returning `orElse`.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case _:
///     return orElse();
/// }
/// ```

@optionalTypeArgs TResult maybeMap<TResult extends Object?>({required TResult orElse(),}){
final _that = this;
switch (_that) {
case _:
  return orElse();

}
}
/// A `switch`-like method, using callbacks.
///
/// Callbacks receives the raw object, upcasted.
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case final Subclass2 value:
///     return ...;
/// }
/// ```

@optionalTypeArgs TResult map<TResult extends Object?>(){
final _that = this;
switch (_that) {
case _:
  throw StateError('Unexpected subclass');

}
}
/// A variant of `map` that fallback to returning `null`.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case _:
///     return null;
/// }
/// ```

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(){
final _that = this;
switch (_that) {
case _:
  return null;

}
}
/// A variant of `when` that fallback to an `orElse` callback.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case _:
///     return orElse();
/// }
/// ```

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>({required TResult orElse(),}) {final _that = this;
switch (_that) {
case _:
  return orElse();

}
}
/// A `switch`-like method, using callbacks.
///
/// As opposed to `map`, this offers destructuring.
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case Subclass2(:final field2):
///     return ...;
/// }
/// ```

@optionalTypeArgs TResult when<TResult extends Object?>() {final _that = this;
switch (_that) {
case _:
  throw StateError('Unexpected subclass');

}
}
/// A variant of `when` that fallback to returning `null`
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case _:
///     return null;
/// }
/// ```

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>() {final _that = this;
switch (_that) {
case _:
  return null;

}
}

}

// dart format on
