import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import openpyxl
import pandas

from emon import EMONCollection


class EMONCollectionExcelTests(unittest.TestCase):
    def test_formats_each_exported_sheet(self):
        data = pandas.DataFrame(
            {
                "baseline_measurement_with_a_long_name": [10, 0, 10],
                "comparison_measurement": [20, 20, 10],
            },
            index=["metric_with_a_name_that_requires_a_wide_first_column", "zero", "equal"],
        )
        collection = EMONCollection([])
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "comparison.xlsx"
            with patch.object(collection, "get_combine", side_effect=lambda *args: data.copy()):
                collection.to_excel(filename)

            workbook = openpyxl.load_workbook(filename)
            try:
                self.assertEqual(workbook.sheetnames, ["SOCKET - socket 0", "CORE - socket 0 core 0"])
                for sheet in workbook:
                    with self.subTest(sheet=sheet.title):
                        self.assertEqual(sheet.freeze_panes, "B2")
                        self.assertGreater(sheet.column_dimensions["A"].width, 40)
                        self.assertGreater(sheet.column_dimensions["B"].width, 30)
                        self.assertGreater(sheet.column_dimensions["C"].width, 20)
                        self.assertEqual(sheet["E1"].value, "min/max")
                        self.assertEqual([sheet.cell(row, 5).value for row in range(2, 5)], [0.5, 0, 1])
                        for row in range(2, 5):
                            self.assertEqual(sheet.cell(row, 5).number_format, "0.00%")
                        formats = list(sheet.conditional_formatting)
                        self.assertEqual(len(formats), 1)
                        self.assertEqual(str(formats[0].sqref), "E2:E4")
                        rule, = sheet.conditional_formatting[formats[0]]
                        self.assertEqual(rule.type, "colorScale")
                        self.assertEqual(
                            [(value.type, value.val) for value in rule.colorScale.cfvo],
                            [("num", 0), ("num", 0.5), ("num", 1)],
                        )
                        self.assertEqual(
                            [color.rgb for color in rule.colorScale.color],
                            ["FFF8696B", "FFFFEB84", "FF63BE7B"],
                        )
            finally:
                workbook.close()

    def test_exports_empty_data_without_invalid_heatmap_range(self):
        collection = EMONCollection([])
        data = pandas.DataFrame(columns=["baseline", "comparison"], dtype=float)
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "empty.xlsx"
            with patch.object(collection, "get_combine", return_value=data):
                collection.to_excel(filename, views=[("socket", "socket 0")])

            workbook = openpyxl.load_workbook(filename)
            try:
                sheet = workbook.active
                self.assertEqual(sheet.freeze_panes, "B2")
                self.assertEqual(sheet["E1"].value, "min/max")
                self.assertEqual(len(sheet.conditional_formatting), 0)
            finally:
                workbook.close()


if __name__ == "__main__":
    unittest.main()
