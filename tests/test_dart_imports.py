"""Tests for Dart import extraction and resolution."""
import pytest

from jcodemunch_mcp.parser.imports import extract_imports, resolve_specifier


@pytest.fixture
def dart_edges_and_specifiers(dart_fixture_content):
    """Return (edges, specifiers) for the Dart sample fixture."""
    edges = extract_imports(dart_fixture_content, "sample.dart", "dart")
    specifiers = {e["specifier"] for e in edges}
    return edges, specifiers


class TestDartImportExtraction:
    """Test _extract_dart_imports via the public extract_imports interface."""

    def test_extracts_package_imports(self, dart_edges_and_specifiers):
        _, specifiers = dart_edges_and_specifiers
        assert "package:flutter/material.dart" in specifiers
        assert "package:provider/provider.dart" in specifiers

    def test_extracts_relative_imports(self, dart_edges_and_specifiers):
        _, specifiers = dart_edges_and_specifiers
        assert "../models/user.dart" in specifiers
        assert "utils.dart" in specifiers

    def test_skips_dart_sdk_imports(self, dart_edges_and_specifiers):
        _, specifiers = dart_edges_and_specifiers
        assert not any(s.startswith("dart:") for s in specifiers)

    def test_captures_show_combinators(self, dart_edges_and_specifiers):
        """R8: show/hide combinator names."""
        edges, _ = dart_edges_and_specifiers
        edge_map = {e["specifier"]: e for e in edges}
        flutter_foundation = edge_map.get("package:flutter/foundation.dart", {})
        assert "kDebugMode" in flutter_foundation.get("names", [])
        assert "kIsWeb" in flutter_foundation.get("names", [])

    def test_extracts_exports(self, dart_edges_and_specifiers):
        """R7: export directives should appear as edges."""
        _, specifiers = dart_edges_and_specifiers
        # export 'package:flutter/widgets.dart' show Widget, State;
        assert "package:flutter/widgets.dart" in specifiers
        # export '../shared/constants.dart';
        assert "../shared/constants.dart" in specifiers

    def test_extracts_conditional_import(self, dart_edges_and_specifiers):
        """R2: conditional imports — the extractor emits both the primary and the
        conditional branch as separate edges."""
        _, specifiers = dart_edges_and_specifiers
        # sample.dart: import 'stub_io.dart' if (dart.library.io) 'real_io.dart';
        # Both specifiers are extracted.
        assert "stub_io.dart" in specifiers
        assert "real_io.dart" in specifiers

    def test_extracts_deferred_import(self, dart_edges_and_specifiers):
        """R2: deferred imports."""
        _, specifiers = dart_edges_and_specifiers
        assert "package:heavy_lib/heavy.dart" in specifiers

    def test_filters_generated_code(self, dart_edges_and_specifiers):
        """R10: *.g.dart files should be excluded."""
        _, specifiers = dart_edges_and_specifiers
        assert "sample.g.dart" not in specifiers

    def test_extracts_non_generated_part(self, dart_edges_and_specifiers):
        """Part directives for non-generated files create edges."""
        _, specifiers = dart_edges_and_specifiers
        assert "sample_part.dart" in specifiers

    def test_tags_part_edges(self):
        edges = extract_imports(
            "part 'sample_part.dart';\npart of 'sample.dart';\n",
            "sample_part.dart",
            "dart",
        )
        edge_map = {edge["specifier"]: edge for edge in edges}
        assert edge_map["sample_part.dart"]["edge_kind"] == "dart_part"
        assert edge_map["sample.dart"]["edge_kind"] == "dart_part_of"


class TestDartPackageResolution:
    """Test resolve_specifier for Dart package: URIs."""

    def test_resolves_package_to_lib(self):
        source_files = {"lib/models/user.dart", "lib/main.dart"}
        result = resolve_specifier(
            "package:myapp/models/user.dart",
            "lib/features/auth/login.dart",
            source_files,
        )
        assert result == "lib/models/user.dart"

    def test_returns_none_for_external_package(self):
        source_files = {"lib/main.dart"}
        result = resolve_specifier(
            "package:http/http.dart",
            "lib/main.dart",
            source_files,
        )
        assert result is None

    def test_resolves_relative_dart_import(self):
        # ../models/user.dart from lib/features/auth/login.dart resolves to
        # lib/features/models/user.dart (one level up from auth, into models)
        source_files = {"lib/features/models/user.dart", "lib/features/auth/login.dart"}
        result = resolve_specifier(
            "../models/user.dart",
            "lib/features/auth/login.dart",
            source_files,
        )
        assert result == "lib/features/models/user.dart"

    def test_resolves_same_directory_dart_import(self):
        source_files = {"lib/features/auth/login.dart", "lib/features/auth/utils.dart"}
        result = resolve_specifier(
            "utils.dart",
            "lib/features/auth/login.dart",
            source_files,
        )
        assert result == "lib/features/auth/utils.dart"

    def test_resolves_same_directory_conditional_dart_imports(self):
        source_files = {
            "lib/platform_stub.dart",
            "lib/platform_io.dart",
            "lib/main.dart",
        }
        assert (
            resolve_specifier("platform_stub.dart", "lib/main.dart", source_files)
            == "lib/platform_stub.dart"
        )
        assert (
            resolve_specifier("platform_io.dart", "lib/main.dart", source_files)
            == "lib/platform_io.dart"
        )

    def test_rejects_path_traversal(self):
        """package: URIs with path traversal must return None."""
        source_files = {"lib/main.dart", "etc/passwd"}
        result = resolve_specifier(
            "package:evil/../../etc/passwd",
            "lib/main.dart",
            source_files,
        )
        assert result is None

    def test_rejects_null_byte(self):
        """package: URIs with null bytes must return None."""
        source_files = {"lib/main.dart"}
        result = resolve_specifier(
            "package:evil/foo\x00bar.dart",
            "lib/main.dart",
            source_files,
        )
        assert result is None
