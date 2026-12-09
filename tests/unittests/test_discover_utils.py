import unittest
from unittest.mock import MagicMock

from tap_ga4.discover import (add_dimensions_to_schema, add_metrics_to_schema,
                              is_valid_alphanumeric_name, to_snake_case)


class TestCanonicalization(unittest.TestCase):

    def test_to_snake_case(self):
        api_name = "audienceId"
        expected_name = "audience_id"
        self.assertEqual(expected_name, to_snake_case(api_name))

    def test_to_snake_case_custom_event(self):
        api_name = "customEvent:pageLocation"
        expected_name = "custom_event_page_location"
        self.assertEqual(expected_name, to_snake_case(api_name))

    def test_to_snake_case_custom_event_capitals(self):
        # Custom events must follow these rules:
        # https://support.google.com/analytics/answer/10085872?hl=en#event-name-rules
        api_name = "customEvent:PageLocation"
        expected_name = "custom_event_page_location"
        self.assertEqual(expected_name, to_snake_case(api_name))


class TestInvalidMetrics(unittest.TestCase):

    def test_valid_metric(self):
        api_name = "metric"
        self.assertTrue(is_valid_alphanumeric_name(api_name))

    def test_valid_metric_with_colon(self):
        api_name = "metric:event"
        self.assertTrue(is_valid_alphanumeric_name(api_name))

    def test_valid_metric_with_brackets(self):
        api_name = "customEvent:customMetric[event]"
        self.assertTrue(is_valid_alphanumeric_name(api_name))

    def test_invalid_metric(self):
        api_name = "metric:(other)"
        self.assertFalse(is_valid_alphanumeric_name(api_name))

    def test_invalid_metric_non_ascii(self):
        api_name = "ÜwÜ"
        self.assertFalse(is_valid_alphanumeric_name(api_name))


class TestSingleTypeSchema(unittest.TestCase):
    """
    Each field has one type, so Postgres targets don't split it into
    __i/__f or __t/__s columns.
    """

    @staticmethod
    def _field(api_name, type_name=None):
        field = MagicMock()
        field.api_name = api_name
        field.type_.name = type_name
        return field

    def test_integer_metric_is_integer_only(self):
        schema = {"properties": {}}
        add_metrics_to_schema(schema, {"sessions": self._field("sessions", "TYPE_INTEGER")})
        self.assertEqual({"type": ["integer", "null"]}, schema["properties"]["sessions"])

    def test_currency_metric_is_number_only(self):
        schema = {"properties": {}}
        add_metrics_to_schema(schema, {"item_revenue": self._field("itemRevenue", "TYPE_CURRENCY")})
        self.assertEqual({"type": ["number", "null"]}, schema["properties"]["item_revenue"])

    def test_date_is_date_time_only(self):
        schema = {"properties": {}}
        add_dimensions_to_schema(schema, {"date": self._field("date")})
        self.assertEqual({"type": ["string", "null"], "format": "date-time"}, schema["properties"]["date"])
