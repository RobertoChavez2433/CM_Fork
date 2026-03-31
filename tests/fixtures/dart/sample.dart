// Tests: import forms (R2)
import 'dart:async';
import 'dart:convert' show json, utf8;
import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart' show kDebugMode, kIsWeb;
import 'package:flutter/services.dart' hide SystemChrome;
import 'package:provider/provider.dart' as provider;
import '../models/user.dart';
import '../models/project.dart' show Project;
import 'utils.dart';

// Tests: conditional import (R2)
import 'stub_io.dart'
    if (dart.library.io) 'real_io.dart';

// Tests: deferred import (R2)
import 'package:heavy_lib/heavy.dart' deferred as heavy;

// Tests: part/part-of (R2)
part 'sample.g.dart';
part 'sample_part.dart';

// Tests: export / barrel (R7)
export 'package:flutter/widgets.dart' show Widget, State;
export '../shared/constants.dart';

// Tests: top-level constants (R5)
/// App version constant.
const String appVersion = '1.0.0';

/// Maximum retry count.
const int maxRetries = 3;

/// Default timeout duration.
final Duration defaultTimeout = Duration(seconds: 30);

// Tests: top-level function
/// Authenticate a token.
bool authenticate(String token) {
  return token.isNotEmpty;
}

// Tests: enum (existing)
/// Status of a request.
enum Status { pending, active, done }

// Tests: type alias (existing)
/// JSON map alias.
typedef JsonMap = Map<String, dynamic>;

/// Callback alias.
typedef VoidCallback = void Function();

// Tests: annotation-aware indexing (R9)
/// User service for managing users.
@immutable
class UserService {
  // Tests: constructors (R4)
  /// Default constructor.
  const UserService(this.baseUrl);

  /// Named constructor.
  UserService.withDefaults() : baseUrl = 'https://api.example.com';

  /// Factory constructor.
  factory UserService.fromConfig(Map<String, dynamic> config) {
    return UserService(config['baseUrl'] as String);
  }

  /// Redirecting constructor.
  UserService.test() : this('https://test.example.com');

  final String baseUrl;

  /// Get user by ID.
  @visibleForTesting
  String getUser(int userId) {
    return 'user-$userId';
  }

  /// Delete a user.
  @Deprecated('Use removeUser instead')
  bool deleteUser(int userId) {
    return true;
  }

  /// Whether the service is ready.
  bool get isReady => true;

  /// Set the timeout.
  set timeout(int value) {}
}

// Tests: class hierarchy — extends + implements (R6)
/// Extended user service.
class ExtendedUserService extends UserService implements Comparable<ExtendedUserService> {
  ExtendedUserService(super.baseUrl);

  @override
  int compareTo(ExtendedUserService other) => 0;
}

// Tests: mixin + with clause (R6)
/// Scrollable behavior.
mixin Scrollable on UserService {
  /// Scroll to offset.
  void scrollTo(double offset) {}
}

/// Logging mixin.
mixin Logging {
  /// Log a message.
  void log(String message) {}
}

/// Service with mixins.
class AdvancedService extends UserService with Scrollable, Logging {
  AdvancedService(super.baseUrl);
}

// Tests: extension with on-type (R14)
/// Helpers for String manipulation.
extension StringExt on String {
  /// Whether the string is blank.
  bool get isBlank => trim().isEmpty;
}

// Tests: extension type (R11)
/// Id wrapper type.
extension type const UserId(int value) implements int {
  /// Create from string.
  factory UserId.parse(String s) => UserId(int.parse(s));

  /// Display string.
  String get display => 'User#$value';
}

// Tests: abstract class
/// Base repository.
abstract class Repository<T> {
  Future<T?> findById(String id);
  Future<List<T>> findAll();
  Future<void> save(T entity);
}

// Tests: sealed class (Dart 3)
/// Result type.
sealed class Result<T> {
  const Result();
}

/// Success result.
class Success<T> extends Result<T> {
  const Success(this.value);
  final T value;
}

/// Failure result.
class Failure<T> extends Result<T> {
  const Failure(this.error);
  final Object error;
}
