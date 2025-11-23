"""
Excel file management utilities for all agents
"""
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.worksheet import Worksheet
import threading


class ExcelManager:
    """Thread-safe Excel file manager"""

    def __init__(self, filename: str):
        """
        Initialize Excel manager

        Args:
            filename: Name of the Excel file
        """
        self.filename = filename
        self.lock = threading.Lock()

    def initialize_workbook(self, headers: List[str]) -> None:
        """
        Initialize a new workbook with headers

        Args:
            headers: List of column headers
        """
        with self.lock:
            if not os.path.exists(self.filename):
                wb = Workbook()
                ws = wb.active
                ws.append(headers)
                wb.save(self.filename)

    def add_row(self, data: Dict[str, Any], headers: List[str]) -> bool:
        """
        Add a row to the Excel file

        Args:
            data: Dictionary with column names as keys
            headers: List of column headers in order

        Returns:
            True if successful, False otherwise
        """
        with self.lock:
            try:
                # Load or create workbook
                if os.path.exists(self.filename):
                    wb = load_workbook(self.filename)
                    ws = wb.active
                else:
                    wb = Workbook()
                    ws = wb.active
                    ws.append(headers)

                # Prepare row data
                row = [data.get(header, '') for header in headers]
                ws.append(row)

                # Save workbook
                wb.save(self.filename)
                wb.close()
                return True
            except Exception as e:
                print(f"Error adding row to {self.filename}: {e}")
                return False

    def update_row(self, email_number: int, updates: Dict[str, Any]) -> bool:
        """
        Update a specific row by email_number

        Args:
            email_number: The email number to identify the row
            updates: Dictionary of column names and new values

        Returns:
            True if successful, False otherwise
        """
        with self.lock:
            try:
                if not os.path.exists(self.filename):
                    return False

                wb = load_workbook(self.filename)
                ws = wb.active

                # Get headers
                headers = [cell.value for cell in ws[1]]

                # Find the row with matching email_number
                for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=False), start=2):
                    if row[0].value == email_number:
                        # Update the row
                        for col_name, new_value in updates.items():
                            if col_name in headers:
                                col_idx = headers.index(col_name) + 1
                                ws.cell(row=row_idx, column=col_idx, value=new_value)

                        wb.save(self.filename)
                        wb.close()
                        return True

                wb.close()
                return False
            except Exception as e:
                print(f"Error updating row in {self.filename}: {e}")
                return False

    def get_all_rows(self) -> List[Dict[str, Any]]:
        """
        Get all rows from the Excel file

        Returns:
            List of dictionaries representing rows
        """
        with self.lock:
            try:
                if not os.path.exists(self.filename):
                    return []

                wb = load_workbook(self.filename)
                ws = wb.active

                # Get headers
                headers = [cell.value for cell in ws[1]]

                # Get all rows
                rows = []
                for row in ws.iter_rows(min_row=2, values_only=True):
                    row_dict = dict(zip(headers, row))
                    rows.append(row_dict)

                wb.close()
                return rows
            except Exception as e:
                print(f"Error reading {self.filename}: {e}")
                return []

    def get_row_by_email_number(self, email_number: int) -> Optional[Dict[str, Any]]:
        """
        Get a specific row by email_number

        Args:
            email_number: The email number to find

        Returns:
            Dictionary representing the row, or None if not found
        """
        rows = self.get_all_rows()
        for row in rows:
            if row.get('email_number') == email_number:
                return row
        return None

    def delete_file(self) -> bool:
        """
        Delete the Excel file

        Returns:
            True if successful, False otherwise
        """
        with self.lock:
            try:
                if os.path.exists(self.filename):
                    os.remove(self.filename)
                    return True
                return False
            except Exception as e:
                print(f"Error deleting {self.filename}: {e}")
                return False
