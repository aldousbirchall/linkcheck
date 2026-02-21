# Test Map: linkcheck holdout suite

Maps every acceptance criterion to its covering test(s).

## REQ-001: File argument acceptance

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ001_file_arguments.py | TestSingleFilePath::test_single_existing_file_is_processed |
| AC1 | test_REQ001_file_arguments.py | TestSingleFilePath::test_single_file_content_is_checked |
| AC2 | test_REQ001_file_arguments.py | TestGlobPatterns::test_glob_pattern_matches_multiple_files |
| AC3 | test_REQ001_file_arguments.py | TestMultipleArguments::test_multiple_args_processes_union |
| AC4 | test_REQ001_file_arguments.py | TestGlobPatterns::test_glob_no_matches_exits_2 |
| AC5 | test_REQ001_file_arguments.py | TestNonexistentFile::test_nonexistent_file_exits_2 |
| AC5 | test_REQ001_file_arguments.py | TestNonexistentFile::test_nonexistent_file_exits_2_subprocess |
| AC5 | test_REQ001_file_arguments.py | TestNonexistentFile::test_nonexistent_file_error_mentions_path |

## REQ-002: URL extraction from markdown

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ002_url_extraction.py | TestInlineLinkExtraction::test_extracts_url_from_inline_link |
| AC1 | test_REQ002_url_extraction.py | TestInlineLinkExtraction::test_extracts_http_url_from_inline_link |
| AC2 | test_REQ002_url_extraction.py | TestRawURLExtraction::test_extracts_raw_url |
| AC2 | test_REQ002_url_extraction.py | TestRawURLExtraction::test_extracts_raw_http_url |
| AC3 | test_REQ002_url_extraction.py | TestNonHTTPSchemes::test_ftp_url_not_extracted |
| AC3 | test_REQ002_url_extraction.py | TestNonHTTPSchemes::test_mailto_url_not_extracted |
| AC4 | test_REQ002_url_extraction.py | TestComplexURLs::test_url_with_query_and_fragment |
| AC4 | test_REQ002_url_extraction.py | TestComplexURLs::test_url_with_path_components |
| AC5 | test_REQ002_url_extraction.py | TestEmptyAndNoURLFiles::test_empty_file_no_error |
| AC6 | test_REQ002_url_extraction.py | TestEmptyAndNoURLFiles::test_file_with_no_urls |
| AC1-2 | test_REQ002_url_extraction.py | TestMultipleURLsInFile::test_multiple_inline_links_extracted |
| AC1-2 | test_REQ002_url_extraction.py | TestMultipleURLsInFile::test_mixed_inline_and_raw_urls |
| AC1-2 (property) | test_REQ001_property_based.py | TestURLExtractionProperties::test_any_http_url_in_inline_link_is_extracted |
| AC2 (property) | test_REQ001_property_based.py | TestURLExtractionProperties::test_any_raw_http_url_is_extracted |
| AC3 (property) | test_REQ001_property_based.py | TestURLExtractionProperties::test_non_http_schemes_never_extracted |

## REQ-003: HTTP HEAD request checking

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ003_head_request.py | TestHeadRequestUsed::test_valid_url_head_200 |
| AC2 | test_REQ003_head_request.py | TestHeadRequestUsed::test_only_head_request_sent |
| AC2 | test_REQ003_head_request.py | TestHeadRequestUsed::test_head_request_called_with_url |

## REQ-004: GET fallback on 405

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ004_get_fallback.py | TestGetFallbackOn405::test_head_405_get_200_reports_valid |
| AC1 | test_REQ004_get_fallback.py | TestGetFallbackOn405::test_head_405_triggers_get_call |
| AC2 | test_REQ004_get_fallback.py | TestGetFallbackOn405::test_head_405_get_404_reports_broken |
| (negative) | test_REQ004_get_fallback.py | TestGetFallbackOn405::test_head_200_does_not_trigger_get |
| (negative) | test_REQ004_get_fallback.py | TestGetFallbackOn405::test_head_404_does_not_trigger_get_fallback |

## REQ-005: Broken link reporting

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ005_broken_reporting.py | TestHTTPErrorReporting::test_404_reports_file_url_status |
| AC1 | test_REQ005_broken_reporting.py | TestHTTPErrorReporting::test_500_reports_as_broken |
| AC1 | test_REQ005_broken_reporting.py | TestHTTPErrorReporting::test_403_reports_as_broken |
| AC2 | test_REQ005_broken_reporting.py | TestConnectionErrorReporting::test_timeout_reports_error_description |
| AC3 | test_REQ005_broken_reporting.py | TestConnectionErrorReporting::test_dns_failure_reports_error_description |
| AC4 | test_REQ005_broken_reporting.py | TestConnectionErrorReporting::test_ssl_error_reports_error_description |
| AC2 | test_REQ005_broken_reporting.py | TestConnectionErrorReporting::test_connection_refused_reports_error |
| AC1 (property) | test_REQ001_property_based.py | TestBrokenReportingProperties::test_broken_url_always_shows_status_and_url |

## REQ-006: Exit codes

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ006_exit_codes.py | TestExitCode0::test_all_valid_exit_0 |
| AC1 | test_REQ006_exit_codes.py | TestExitCode0::test_no_urls_exit_0 |
| AC1 | test_REQ006_exit_codes.py | TestExitCode0::test_empty_file_exit_0 |
| AC2 | test_REQ006_exit_codes.py | TestExitCode1::test_one_broken_exit_1 |
| AC2 | test_REQ006_exit_codes.py | TestExitCode1::test_mixed_valid_and_broken_exit_1 |
| AC2 | test_REQ006_exit_codes.py | TestExitCode1::test_connection_error_exit_1 |
| AC3 | test_REQ006_exit_codes.py | TestExitCode2::test_no_arguments_exit_2 |
| AC4 | test_REQ006_exit_codes.py | TestExitCode2::test_nonexistent_file_exit_2 |
| AC5 | test_REQ006_exit_codes.py | TestExitCode2::test_invalid_timeout_exit_2 |
| AC5 | test_REQ006_exit_codes.py | TestExitCode2::test_invalid_timeout_exit_2_subprocess |
| AC3 | test_REQ006_exit_codes.py | TestExitCode2::test_no_arguments_exit_2_subprocess |
| AC1 (property) | test_REQ001_property_based.py | TestExitCodeProperties::test_any_2xx_means_exit_0 |
| AC2 (property) | test_REQ001_property_based.py | TestExitCodeProperties::test_any_4xx_5xx_means_exit_1 |

## REQ-007: Timeout flag

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ007_timeout.py | TestDefaultTimeout::test_default_timeout_10_seconds |
| AC2 | test_REQ007_timeout.py | TestCustomTimeout::test_custom_timeout_5_seconds |
| AC2 | test_REQ007_timeout.py | TestCustomTimeout::test_custom_timeout_30_seconds |
| AC3 | test_REQ007_timeout.py | TestInvalidTimeout::test_non_numeric_timeout_exit_2 |
| AC3 | test_REQ007_timeout.py | TestInvalidTimeout::test_empty_timeout_exit_2 |

## REQ-008: Verbose flag

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ008_verbose.py | TestVerboseShowsAll::test_verbose_shows_valid_urls |
| AC2 | test_REQ008_verbose.py | TestNonVerboseHidesValid::test_non_verbose_hides_valid_urls |
| AC2 | test_REQ008_verbose.py | TestNonVerboseHidesValid::test_non_verbose_still_shows_broken |
| AC3 | test_REQ008_verbose.py | TestVerboseShowsAll::test_verbose_shows_mixed_valid_and_broken |

## REQ-009: Redirect following

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ009_redirects.py | TestRedirectFollowing::test_single_redirect_to_200 |
| AC2 | test_REQ009_redirects.py | TestRedirectFollowing::test_five_redirects_to_200 |
| AC3 | test_REQ009_redirects.py | TestRedirectFollowing::test_too_many_redirects_reported_broken |

## REQ-010: Duplicate URL deduplication

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ010_deduplication.py | TestDeduplication::test_same_url_checked_once |
| AC1 | test_REQ010_deduplication.py | TestDeduplication::test_dedup_with_valid_url_across_files |
| AC2 | test_REQ010_deduplication.py | TestDeduplication::test_broken_url_reported_in_both_files |
| (negative) | test_REQ010_deduplication.py | TestDeduplication::test_different_urls_checked_separately |
| (cross-req) | test_REQ010_deduplication.py | TestDeduplication::test_summary_counts_unique_urls |
| AC1 (property) | test_REQ001_property_based.py | TestDeduplicationProperties::test_same_url_in_n_files_checked_once |

## REQ-011: Summary line

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ011_summary.py | TestSummaryLine::test_summary_format_with_broken |
| AC2 | test_REQ011_summary.py | TestSummaryLine::test_summary_zero_urls |
| (extra) | test_REQ011_summary.py | TestSummaryLine::test_summary_all_valid |
| (extra) | test_REQ011_summary.py | TestSummaryLine::test_summary_all_broken |
| (extra) | test_REQ011_summary.py | TestSummaryLine::test_summary_is_last_line |
| (extra) | test_REQ011_summary.py | TestSummaryLine::test_summary_single_file_single_url |
| AC1 (property) | test_REQ001_property_based.py | TestSummaryProperties::test_summary_url_count_matches_unique_urls |

## REQ-012: Malformed URL handling

| AC | Test File | Test Name |
|---|---|---|
| AC1 | test_REQ012_malformed_urls.py | TestMalformedURLs::test_empty_host_url |
| AC2 | test_REQ012_malformed_urls.py | TestMalformedURLs::test_percent_encoded_garbage |
| (extra) | test_REQ012_malformed_urls.py | TestMalformedURLs::test_malformed_url_does_not_crash_tool |
| (extra) | test_REQ012_malformed_urls.py | TestMalformedURLs::test_url_with_spaces |

## Structural / Package tests

| Concern | Test File | Test Name |
|---|---|---|
| CLI invocation | test_structure.py | TestPackageStructure::test_module_invocable |
| Import path | test_structure.py | TestPackageStructure::test_main_function_importable |
| Return type | test_structure.py | TestPackageStructure::test_main_returns_int |
| Usage on no args | test_structure.py | TestPackageStructure::test_no_args_prints_usage |
| Help flag | test_structure.py | TestPackageStructure::test_help_flag |

## Coverage Summary

| Requirement | ACs | Tests | Property-Based |
|---|---|---|---|
| REQ-001 | 5 | 8 | 0 |
| REQ-002 | 6 | 12 | 3 |
| REQ-003 | 2 | 3 | 0 |
| REQ-004 | 2 | 5 | 0 |
| REQ-005 | 4 | 7 | 1 |
| REQ-006 | 5 | 11 | 2 |
| REQ-007 | 3 | 5 | 0 |
| REQ-008 | 3 | 4 | 0 |
| REQ-009 | 3 | 3 | 0 |
| REQ-010 | 2 | 5 | 1 |
| REQ-011 | 2 | 6 | 1 |
| REQ-012 | 2 | 4 | 0 |
| Structure | - | 5 | 0 |
| **Total** | **39** | **86** | **8** |
