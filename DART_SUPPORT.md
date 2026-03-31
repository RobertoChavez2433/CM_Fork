# Dart Support in jcodemunch-mcp

## Overview

Dart has first-class support in jcodemunch-mcp, matching the depth of Python/JS/TS/Go/Rust/C#.

## Grammar

Uses [nielsenko/tree-sitter-dart](https://github.com/nielsenko/tree-sitter-dart) for parsing, which achieves 100% parse success on the Dart corpus. Falls back to the language-pack grammar if the nielsenko package is not installed.

## Symbol Extraction

| Symbol Type | Node Type | Example |
|-------------|-----------|---------|
| Class | `class_declaration` | `class UserService {}` |
| Mixin | `mixin_declaration` | `mixin Scrollable on Widget {}` |
| Extension | `extension_declaration` | `extension StringExt on String {}` |
| Extension Type | `extension_type_declaration` | `extension type UserId(int value) {}` |
| Enum | `enum_declaration` | `enum Status { active, done }` |
| Function | `function_signature` | `void main() {}` |
| Method | `method_signature` | `String getUser(int id) {}` |
| Getter | `getter_signature` | `bool get isReady => true;` |
| Setter | `setter_signature` | `set timeout(int v) {}` |
| Constructor | `constructor_signature` | `const Foo(this.x);` |
| Type Alias | `type_alias` | `typedef JsonMap = Map<String, dynamic>;` |
| Constant | `initialized_variable_definition` | `const appVersion = '1.0.0';` |

## Import Graph

All Dart import forms are supported:

- `import 'package:foo/bar.dart';` — package imports (resolved to `lib/` for self-package)
- `import '../models/user.dart';` — relative imports
- `import 'dart:async';` — SDK imports (skipped in graph — not project code)
- `export 'package:foo/bar.dart';` — re-exports (appear as edges in dependency graph)
- `part 'foo_part.dart';` / `part of 'foo.dart';` — part directives
- `import 'foo.dart' if (dart.library.io) 'bar.dart';` — conditional imports
- `import 'foo.dart' deferred as foo;` — deferred imports
- `import 'foo.dart' show Foo, Bar;` — show combinators (names captured)
- `import 'foo.dart' hide Baz;` — hide combinators

## Class Hierarchy

Supports all Dart class relationship keywords:
- `extends` — single inheritance
- `implements` — interface implementation
- `with` — mixin application

## Generated Code Filtering

Files matching these patterns are excluded from the import graph:
- `*.g.dart` — json_serializable, built_value
- `*.freezed.dart` — freezed
- `*.mocks.dart` — mockito

## Annotations

The following annotations are captured as decorators on symbols:
- `@override`
- `@deprecated` / `@Deprecated('message')`
- `@visibleForTesting`
- `@immutable`
- Any custom annotation

## Flutter Project Configuration

- Point `index_folder` at the project root (where `pubspec.yaml` lives), not `lib/`.
- `package:` imports are resolved via the `lib/` directory convention — `package:myapp/foo.dart` maps to `lib/foo.dart`.
- Mono-repo support: index each package separately (each `pubspec.yaml` root is one repo).

## Tool Examples

### get_file_outline on a Dart file

```json
{
  "file": "lib/services/user_service.dart",
  "symbols": [
    {"name": "UserService", "kind": "class", "line": 12, "decorators": ["@immutable"]},
    {"name": "UserService", "kind": "constructor", "line": 15, "parent": "UserService"},
    {"name": "getUser", "kind": "method", "line": 20, "parent": "UserService", "decorators": ["@visibleForTesting"]}
  ]
}
```

### find_importers for a Dart file

```json
{
  "file": "lib/core/database/database_service.dart",
  "importer_count": 8,
  "importers": [
    "lib/features/auth/data/auth_repository.dart",
    "lib/features/entries/data/entry_repository.dart"
  ]
}
```

### get_class_hierarchy with mixin chains

```json
{
  "class": "AdvancedService",
  "extends": "UserService",
  "implements": [],
  "with": ["Scrollable", "Logging"],
  "ancestors": ["UserService", "Object"]
}
```

## File Watcher

The watcher auto-detects `.dart` file changes (add/modify/delete) and triggers incremental re-indexing. No extra configuration needed.
