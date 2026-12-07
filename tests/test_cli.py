import io
import random
import unittest
from mt940_balance_check.cli import main

H = b':20:REF\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n'


class CliTests(unittest.TestCase):
    def run_cli(self, data, args, opener=None):
        out, err = io.StringIO(), io.StringIO()
        if opener is None:
            opener = lambda path: data
        code = main(args, out, err, opener)
        return code, out.getvalue(), err.getvalue()

    def test_clean(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_entry(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260102D12,50NTRFREF\n:86:CARD\n:62F:C260102EUR87,50\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_two_statements(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D10,00NTRFREF1\n:62F:C260101EUR90,00\n$\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:2\n:60F:C260102EUR90,00\n:62F:C260102EUR90,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_two_pages(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:5/1\n:60F:C260101EUR100,00\n:61:260101D10,00NTRFREF\n:62M:C260101EUR90,00\n$\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:5/2\n:60M:C260101EUR90,00\n:61:260101D5,00NTRFREF2\n:62F:C260101EUR85,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_two_accounts(self):
        self.assertEqual(self.run_cli(b':20:A\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:B\n:25:EXAMPLE-ACCOUNT-2\n:28C:7\n:60F:C260101USD50,00\n:62F:C260101USD50,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_year_restart_on(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:12\n:60F:C261231EUR100,00\n:62F:C261231EUR100,00\n$\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C270101EUR100,00\n:62F:C270101EUR100,00\n', ['--year-restart', 'file.txt']), (0, 'verdict clean\n', ''))

    def test_rd(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101RD12,50NTRFREF\n:62F:C260101EUR112,50\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_rc(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101RC12,50NTRFREF\n:62F:C260101EUR87,50\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_zero_credit(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101C0,00NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_available(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n:64:C260101EUR50,00\n:65:C260102EUR40,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_crlf(self):
        self.assertEqual(self.run_cli(b':20:REF\r\n:25:EXAMPLE-ACCOUNT-1\r\n:28C:1\r\n:60F:C260101EUR100,00\r\n:62F:C260101EUR100,00\r\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_block(self):
        self.assertEqual(self.run_cli(b'{1:F01BANK}{4:\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n-}', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_json_clean(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['--json', 'file.txt']), (0, '{"count":0,"findings":[],"verdict":"clean"}\n', ''))

    def test_leap(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C000229EUR100,00\n:62F:C000229EUR100,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_booking_ok(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:2601010229D1,00NTRFREF\n:62F:C260101EUR99,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_cont34(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\nXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX\n:62F:C260101EUR99,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_leading_zero(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:00001\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:2\n:60F:C260102EUR100,00\n:62F:C260102EUR100,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_funds_ok(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101CR12,50NTRFREF\n:62F:C260101EUR112,50\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_scale_pages(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:2\n:60F:C260102EUR100,000\n:62F:C260102EUR100,000\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_dash(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['-']), (0, 'verdict clean\n', ''))

    def test_json_year(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['--json', '--year-restart', 'file.txt']), (0, '{"count":0,"findings":[],"verdict":"clean"}\n', ''))

    def test_type_nzzz(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NZZZREF\n:62F:C260101EUR99,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_interleave(self):
        self.assertEqual(self.run_cli(b':20:A\n:25:EXAMPLE-ACCOUNT-1\n:28C:5/1\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n$\n:20:B\n:25:EXAMPLE-ACCOUNT-2\n:28C:7\n:60F:C260101USD50,00\n:62F:C260101USD50,00\n$\n:20:A2\n:25:EXAMPLE-ACCOUNT-1\n:28C:5/2\n:60M:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_optional_21(self):
        self.assertEqual(self.run_cli(b':20:REF\n:21:REL\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_mismatch(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR90,00\n', ['file.txt']), (1, 'line 5 closing-mismatch stated C 90,00 computed C 100,00 difference -10,00\nverdict findings 1\n', ''))

    def test_negative(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR10,00\n:61:260101D20,00NTRFREF\n:62F:C260101EUR0,00\n', ['file.txt']), (1, 'line 6 closing-mismatch stated C 0,00 computed D 10,00 difference 10,00\nverdict findings 1\n', ''))

    def test_debit_open(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:D260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 closing-mismatch stated C 100,00 computed D 100,00 difference 200,00\nverdict findings 1\n', ''))

    def test_gap(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:2\n:60F:C260102EUR80,00\n:62F:C260102EUR80,00\n', ['file.txt']), (1, 'line 10 opening-gap stated C 80,00 EUR previous C 100,00 EUR\nverdict findings 1\n', ''))

    def test_gap_scale(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:2\n:60F:C260102EUR90,000\n:62F:C260102EUR90,000\n', ['file.txt']), (1, 'line 10 opening-gap stated C 90,000 EUR previous C 100,00 EUR\nverdict findings 1\n', ''))

    def test_date_across(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260102EUR100,00\n:62F:C260102EUR100,00\n$\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:2\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 10 date-order\nverdict findings 1\n', ''))

    def test_date_inside(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260102EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 date-order\nverdict findings 1\n', ''))

    def test_both_chain(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260102EUR100,00\n:62F:C260102EUR100,00\n$\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:2\n:60F:C260101EUR80,00\n:62F:C260101EUR80,00\n', ['file.txt']), (1, 'line 10 opening-gap stated C 80,00 EUR previous C 100,00 EUR\nline 10 date-order\nverdict findings 2\n', ''))

    def test_trail(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n:86:AFTER\n', ['file.txt']), (1, 'line 6 trailing-86\nverdict findings 1\n', ''))

    def test_orphan(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:86:ORPHAN\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 orphan-86\nverdict findings 1\n', ''))

    def test_orphan2(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\n:86:ONE\n:86:TWO\n:62F:C260101EUR99,00\n', ['file.txt']), (1, 'line 7 orphan-86\nverdict findings 1\n', ''))

    def test_zero_mark(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:D260101EUR0,00\n:62F:C260101EUR0,00\n', ['file.txt']), (1, 'line 4 zero-mark\nverdict findings 1\n', ''))

    def test_amount_form(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100.00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 amount-form\nverdict findings 1\n', ''))

    def test_mark(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:X260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 mark\nverdict findings 1\n', ''))

    def test_mark_r(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:R260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 mark\nverdict findings 1\n', ''))

    def test_date(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260229EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 date\nverdict findings 1\n', ''))

    def test_currency(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101eur100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 currency\nverdict findings 1\n', ''))

    def test_currency_mix(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101USD100,00\n', ['file.txt']), (1, 'line 5 currency\nverdict findings 1\n', ''))

    def test_funds(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101CX12,50NTRFREF\n:62F:C260101EUR112,50\n', ['file.txt']), (1, 'line 5 funds-code\nverdict findings 1\n', ''))

    def test_funds_mismatch(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101CX12,50NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 funds-code\nline 6 closing-mismatch stated C 100,00 computed C 112,50 difference -12,50\nverdict findings 2\n', ''))

    def test_type_code(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101C12,50nTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 type-code\nverdict findings 1\n', ''))

    def test_reference(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101C12,50NTRFREF@\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 reference\nverdict findings 1\n', ''))

    def test_reference_20(self):
        self.assertEqual(self.run_cli(b':20:\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 1 reference-20\nverdict findings 1\n', ''))

    def test_reference_21(self):
        self.assertEqual(self.run_cli(b':20:REF\n:21:BAD@\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 reference-21\nverdict findings 1\n', ''))

    def test_account(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE@\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 account\nverdict findings 1\n', ''))

    def test_account_no_gap(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:EXAMPLE@\n:28C:2\n:60F:C260102EUR80,00\n:62F:C260102EUR80,00\n', ['file.txt']), (1, 'line 8 account\nverdict findings 1\n', ''))

    def test_statement_number(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:3\n:60F:C260102EUR100,00\n:62F:C260102EUR100,00\n', ['file.txt']), (1, 'line 9 statement-number\nverdict findings 1\n', ''))

    def test_year_restart_off(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:12\n:60F:C261231EUR100,00\n:62F:C261231EUR100,00\n$\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C270101EUR100,00\n:62F:C270101EUR100,00\n', ['file.txt']), (1, 'line 9 statement-number\nverdict findings 1\n', ''))

    def test_num_and_seq(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:3/2\n:60F:C260102EUR100,00\n:62F:C260102EUR100,00\n', ['file.txt']), (1, 'line 9 sequence\nline 9 statement-number\nverdict findings 2\n', ''))

    def test_bad_num_gap(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:NOPE\n:60F:C260102EUR80,00\n:62F:C260102EUR80,00\n', ['file.txt']), (1, 'line 9 statement-number\nline 10 opening-gap stated C 80,00 EUR previous C 100,00 EUR\nverdict findings 2\n', ''))

    def test_sequence(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1/0\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 3 sequence\nverdict findings 1\n', ''))

    def test_zero_both(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:0/0\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 3 statement-number\nverdict findings 1\n', ''))

    def test_amount_scale(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,000NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 amount-scale got 3 want 2\nverdict findings 1\n', ''))

    def test_close_scale(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,000\n', ['file.txt']), (1, 'line 5 amount-scale got 3 want 2\nverdict findings 1\n', ''))

    def test_avail_scale(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n:64:C260101EUR100,000\n', ['file.txt']), (1, 'line 6 amount-scale got 3 want 2\nverdict findings 1\n', ''))

    def test_avail_ccy(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n:64:C260101USD50,00\n', ['file.txt']), (1, 'line 6 currency\nverdict findings 1\n', ''))

    def test_amount_limit(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR12345678901234,5\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 amount-limit\nverdict findings 1\n', ''))

    def test_amount_limit_entry(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D12345678901234,5NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 amount-limit\nverdict findings 1\n', ''))

    def test_info_long(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\n:86:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\n:62F:C260101EUR99,00\n', ['file.txt']), (1, 'line 6 info-long 66\nverdict findings 1\n', ''))

    def test_info_lines(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\n:86:ONE\nMORE\nMORE\nMORE\nMORE\nMORE\nMORE\n:62F:C260101EUR99,00\n', ['file.txt']), (1, 'line 12 info-lines 7\nverdict findings 1\n', ''))

    def test_line_long(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 line-long 201\nverdict findings 1\n', ''))

    def test_line_extra(self):
        self.assertEqual(self.run_cli(b':20:REF\n\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 line-extra\nverdict findings 1\n', ''))

    def test_blanks_once(self):
        self.assertEqual(self.run_cli(b':20:REF\n\n\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 line-extra\nverdict findings 1\n', ''))

    def test_second_newline(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n\n', ['file.txt']), (1, 'line 6 line-extra\nverdict findings 1\n', ''))

    def test_order(self):
        self.assertEqual(self.run_cli(b'HELLO\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 1 order text\nverdict findings 1\n', ''))

    def test_order86(self):
        self.assertEqual(self.run_cli(b':86:EARLY\n:20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 1 order 86\nverdict findings 1\n', ''))

    def test_duplicate(self):
        self.assertEqual(self.run_cli(b':20:REF\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 duplicate 20\nverdict findings 1\n', ''))

    def test_dup21(self):
        self.assertEqual(self.run_cli(b':20:REF\n:21:REL\n:21:REL2\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 3 duplicate 21\nverdict findings 1\n', ''))

    def test_dup25(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:25:OTHER\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 3 duplicate 25\nverdict findings 1\n', ''))

    def test_dup28(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:28C:2\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 duplicate 28C\nverdict findings 1\n', ''))

    def test_unknown(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:90:FOO\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 unknown-tag 90\nverdict findings 1\n', ''))

    def test_unknown_cont(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:90:FOO\nBAR\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 unknown-tag 90\nverdict findings 1\n', ''))

    def test_balance_tag(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 balance-tag 60F\nverdict findings 1\n', ''))

    def test_second_close(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n:62F:C260101EUR90,00\n', ['file.txt']), (1, 'line 6 balance-tag 62F\nverdict findings 1\n', ''))

    def test_open_60m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60M:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 balance-tag 60M\nverdict findings 1\n', ''))

    def test_unclosed(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1/1\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 balance-tag 62M\nverdict findings 1\n', ''))

    def test_omitted_m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 balance-tag 62M\nverdict findings 1\n', ''))

    def test_balance_extra(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n:64:C260101EUR100,00\n:64:C260101EUR90,00\n', ['file.txt']), (1, 'line 7 balance-extra 64\nverdict findings 1\n', ''))

    def test_sixty5(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n:65:C260101EUR1,00\n:65:C260102EUR1,00\n:65:C260103EUR1,00\n:65:C260104EUR1,00\n:65:C260105EUR1,00\n:65:C260106EUR1,00\n:65:C260107EUR1,00\n', ['file.txt']), (1, 'line 12 balance-extra 65\nverdict findings 1\n', ''))

    def test_entry_limit(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n' + b''.join(b':61:260101D0,01NTRFREF%03d\n' % i for i in range(1, 202)) + b':62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 205 entry-limit\nverdict findings 1\n', ''))

    def test_missing(self):
        self.assertEqual(self.run_cli(b':61:260101C1,00NTRFREF\n', ['file.txt']), (1, 'line 1 missing 20\nline 1 missing 25\nline 1 missing 28C\nline 1 missing 60\nline 1 missing 62\nline 1 order 61\nverdict findings 6\n', ''))

    def test_cont35(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\nXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX\n:62F:C260101EUR99,00\n', ['file.txt']), (1, 'line 6 line-long 35\nverdict findings 1\n', ''))

    def test_cont2(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\nXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX\nEXTRA\n:62F:C260101EUR99,00\n', ['file.txt']), (1, 'line 7 line-extra\nverdict findings 1\n', ''))

    def test_cont3(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\nA\nB\nC\n:62F:C260101EUR99,00\n', ['file.txt']), (1, 'line 7 line-extra\nverdict findings 1\n', ''))

    def test_underscore(self):
        self.assertEqual(self.run_cli(b':20:REF_1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 1 reference-20\nverdict findings 1\n', ''))

    def test_ref17(self):
        self.assertEqual(self.run_cli(b':20:AAAAAAAAAAAAAAAAA\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 1 reference-20\nverdict findings 1\n', ''))

    def test_acct36(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 account\nverdict findings 1\n', ''))

    def test_book_bad(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:2601010230D1,00NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 date\nverdict findings 1\n', ''))

    def test_json_mismatch(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR90,00\n', ['--json', 'file.txt']), (1, '{"count":1,"findings":[{"code":"closing-mismatch","computed_amount":"100,00","computed_mark":"C","difference":"-10,00","line":5,"stated_amount":"90,00","stated_mark":"C"}],"verdict":"findings"}\n', ''))

    def test_json_unknown(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:90:FOO\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['--json', 'file.txt']), (1, '{"count":1,"findings":[{"code":"unknown-tag","line":4,"tag":"90"}],"verdict":"findings"}\n', ''))

    def test_json_gap(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:EXAMPLE-ACCOUNT-1\n:28C:2\n:60F:C260102EUR80,00\n:62F:C260102EUR80,00\n', ['--json', 'file.txt']), (1, '{"count":1,"findings":[{"code":"opening-gap","line":10,"previous_amount":"100,00","previous_currency":"EUR","previous_mark":"C","stated_amount":"80,00","stated_currency":"EUR","stated_mark":"C"}],"verdict":"findings"}\n', ''))

    def test_json_scale(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,000NTRFREF\n:62F:C260101EUR100,00\n', ['--json', 'file.txt']), (1, '{"count":1,"findings":[{"code":"amount-scale","got":3,"line":5,"want":2}],"verdict":"findings"}\n', ''))

    def test_json_info(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\n:86:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\n:62F:C260101EUR99,00\n', ['--json', 'file.txt']), (1, '{"count":1,"findings":[{"code":"info-long","length":66,"line":6}],"verdict":"findings"}\n', ''))

    def test_json_lines(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D1,00NTRFREF\n:86:ONE\nMORE\nMORE\nMORE\nMORE\nMORE\nMORE\n:62F:C260101EUR99,00\n', ['--json', 'file.txt']), (1, '{"count":1,"findings":[{"code":"info-lines","count":7,"line":12}],"verdict":"findings"}\n', ''))

    def test_json_missing(self):
        self.assertEqual(self.run_cli(b':61:260101C1,00NTRFREF\n', ['--json', 'file.txt']), (1, '{"count":6,"findings":[{"code":"missing","line":1,"tag":"20"},{"code":"missing","line":1,"tag":"25"},{"code":"missing","line":1,"tag":"28C"},{"code":"missing","line":1,"tag":"60"},{"code":"missing","line":1,"tag":"62"},{"code":"order","line":1,"tag":"61"}],"verdict":"findings"}\n', ''))

    def test_json_limit(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D12345678901234,5NTRFREF\n:62F:C260101EUR100,00\n', ['--json', 'file.txt']), (1, '{"count":1,"findings":[{"code":"amount-limit","line":5}],"verdict":"findings"}\n', ''))

    def test_cr(self):
        self.assertEqual(self.run_cli(b'\r', ['file.txt']), (2, '', 'unreadable cr\n'))

    def test_nul(self):
        self.assertEqual(self.run_cli(b'\x00', ['file.txt']), (2, '', 'unreadable nul\n'))

    def test_utf8(self):
        self.assertEqual(self.run_cli(b'\xff', ['file.txt']), (2, '', 'unreadable utf8\n'))

    def test_char(self):
        self.assertEqual(self.run_cli(b'\xc3\xa9\n', ['file.txt']), (2, '', 'unreadable char\n'))

    def test_tab(self):
        self.assertEqual(self.run_cli(b'\t', ['file.txt']), (2, '', 'unreadable char\n'))

    def test_del(self):
        self.assertEqual(self.run_cli(b'\x7f', ['file.txt']), (2, '', 'unreadable char\n'))

    def test_empty(self):
        self.assertEqual(self.run_cli(b'\n', ['file.txt']), (2, '', 'unreadable empty\n'))

    def test_spaces(self):
        self.assertEqual(self.run_cli(b" " * 65536, ['file.txt']), (2, '', 'unreadable empty\n'))

    def test_size_exact(self):
        self.assertEqual(self.run_cli(b"a" * 65536, ['file.txt']), (2, '', 'unreadable tags\n'))

    def test_block_open(self):
        self.assertEqual(self.run_cli(b'{1:F01\n', ['file.txt']), (2, '', 'unreadable block\n'))

    def test_size(self):
        self.assertEqual(self.run_cli(b"a" * 65537, ['file.txt']), (2, '', 'unreadable size\n'))

    def test_size_cr(self):
        self.assertEqual(self.run_cli(b"\r" * 65537, ['file.txt']), (2, '', 'unreadable size\n'))

    def test_cr_nul(self):
        self.assertEqual(self.run_cli(b'\r\x00', ['file.txt']), (2, '', 'unreadable cr\n'))

    def test_io(self):
        def opener(path):
            raise OSError()
        self.assertEqual(self.run_cli(None, ['file.txt'], opener), (2, '', 'unreadable io\n'))

    def test_io_unicode(self):
        def opener(path):
            raise UnicodeError()
        self.assertEqual(self.run_cli(None, ['file.txt'], opener), (2, '', 'unreadable io\n'))

    def test_io_recursion(self):
        def opener(path):
            raise RecursionError()
        self.assertEqual(self.run_cli(None, ['file.txt'], opener), (2, '', 'unreadable io\n'))

    def test_io_type(self):
        for data in ('', bytearray(b'x')):
            self.assertEqual(self.run_cli(data, ['file.txt']), (2, '', 'unreadable io\n'))

    def test_argv(self):
        self.assertEqual(self.run_cli(b'x', []), (2, '', 'unreadable argv\n'))

    def test_argv_help(self):
        self.assertEqual(self.run_cli(b'x', ['--help', 'file.txt']), (2, '', 'unreadable argv\n'))

    def test_argv_year_json(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['--year-restart', '--json', 'file.txt']), (2, '', 'unreadable argv\n'))

    def test_argv_two(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['a.txt', 'b.txt']), (2, '', 'unreadable argv\n'))

    def test_argv_json_after(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['a.txt', '--json']), (2, '', 'unreadable argv\n'))

    def test_argv_empty(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['']), (2, '', 'unreadable argv\n'))

    def test_argv_dashfile(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE-ACCOUNT-1\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['-file']), (2, '', 'unreadable argv\n'))

    def test_tags(self):
        self.assertEqual(self.run_cli(b'HELLO\n', ['file.txt']), (2, '', 'unreadable tags\n'))

    def test_fuzz(self):
        rng = random.Random(9110)
        for _ in range(200):
            data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 80)))
            self.run_cli(data, ['file.txt'])
        alphabet = ':$/- \nABCDEFG0123456789,'
        for _ in range(200):
            data = "".join(rng.choice(alphabet) for _ in range(rng.randrange(0, 80)))
            self.run_cli(data, ['file.txt'])

    def test_plain_end(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D10,00NTRFREF1\n:62F:C260101EUR90,00\n-}\n:20:REF2\n:25:A\n:28C:2\n:60F:C260102EUR90,00\n:62F:C260102EUR90,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_plain_space(self):
        self.assertEqual(self.run_cli(b':20:REF\n-} \n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 line-extra\nverdict findings 1\n', ''))

    def test_block_no_end(self):
        self.assertEqual(self.run_cli(b'{4:\n:20:REF\n', ['file.txt']), (2, '', 'unreadable block\n'))

    def test_block_second(self):
        self.assertEqual(self.run_cli(b'{1:F01BANK}{4:\n:20:REF\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n-}\n{4:\n:20:X\n', ['file.txt']), (2, '', 'unreadable block\n'))

    def test_block_mid(self):
        self.assertEqual(self.run_cli(b'{1:F01BANK}{4:\n:20:REF\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00-}TAIL\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_block_dollar(self):
        self.assertEqual(self.run_cli(b'{1:F01BANK}{4:\n:20:REF1\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:61:260101D10,00NTRFREF1\n:62F:C260101EUR90,00\n$\n:20:REF2\n:25:A\n:28C:2\n:60F:C260102EUR90,00\n:62F:C260102EUR90,00\n-}', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_block_line(self):
        self.assertEqual(self.run_cli(b'{1:F01BANK}{4:\n:20:REF\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR90,00\n-}', ['file.txt']), (1, 'line 6 closing-mismatch stated C 90,00 computed C 100,00 difference -10,00\nverdict findings 1\n', ''))

    def test_entry_limit_later(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n' + b''.join(b':61:260101D0,01NTRFREF%03d\n' % i for i in range(1, 201)) + b':86:' + b'A' * 66 + b'\n:61:260101D0,01NTRFREF201\n:86:IGNORED\n:61:260101D0,01NTRFREF202\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 205 info-long 66\nline 206 entry-limit\nverdict findings 2\n', ''))

    def test_rejected_cont(self):
        self.assertEqual(self.run_cli(H + b':62F:C260101EUR100,00\n:86:AFTER\nMORE\n', ['file.txt']), (1, 'line 6 trailing-86\nverdict findings 1\n', ''))

    def test_dup_cont(self):
        self.assertEqual(self.run_cli(b':20:REF\n:20:REF2\nMORE\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 duplicate 20\nverdict findings 1\n', ''))

    def test_mark_rc(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1\n:60F:RC260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 mark\nverdict findings 1\n', ''))

    def test_ccy_before_scale(self):
        self.assertEqual(self.run_cli(H + b':62F:C260101USD100,000\n', ['file.txt']), (1, 'line 5 currency\nverdict findings 1\n', ''))

    def test_amount_limit_shape(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1\n:60F:C260101EUR1234567890123456\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 amount-limit\nverdict findings 1\n', ''))
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1\n:60F:C260101EUR12345678901234.5\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 amount-limit\nverdict findings 1\n', ''))

    def test_entry_five(self):
        self.assertEqual(self.run_cli(H + b':61:26010112345C1,00NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 date\nverdict findings 1\n', ''))

    def test_entry_mark(self):
        self.assertEqual(self.run_cli(H + b':61:260101X1,00NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 mark\nverdict findings 1\n', ''))
        self.assertEqual(self.run_cli(H + b':61:260101c1,00NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 mark\nverdict findings 1\n', ''))

    def test_funds_nodigit(self):
        self.assertEqual(self.run_cli(H + b':61:260101CNTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 amount-form\nverdict findings 1\n', ''))

    def test_funds_lower(self):
        self.assertEqual(self.run_cli(H + b':61:260101Cr12,50NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 amount-form\nverdict findings 1\n', ''))

    def test_funds_noccy(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1\n:60F:X260101EUR100,00\n:61:260101CX12,50NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 mark\nverdict findings 1\n', ''))

    def test_entry_zero(self):
        self.assertEqual(self.run_cli(H + b':61:260101D0,00NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 zero-mark\nverdict findings 1\n', ''))
        self.assertEqual(self.run_cli(H + b':61:260101RC0,00NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 zero-mark\nverdict findings 1\n', ''))
        self.assertEqual(self.run_cli(H + b':61:260101RD0,00NTRFREF\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 zero-mark\nverdict findings 1\n', ''))
        self.assertEqual(self.run_cli(H + b':62F:D260101USD0,000\n', ['file.txt']), (1, 'line 5 zero-mark\nverdict findings 1\n', ''))

    def test_bank_ref(self):
        self.assertEqual(self.run_cli(H + b':61:260101D1,00NTRFREF//BANK\n:62F:C260101EUR99,00\n', ['file.txt']), (0, 'verdict clean\n', ''))
        self.assertEqual(self.run_cli(H + b':61:260101D1,00NTRFREF///BANK\n:62F:C260101EUR99,00\n', ['file.txt']), (0, 'verdict clean\n', ''))

    def test_bank_second(self):
        self.assertEqual(self.run_cli(H + b':61:260101D1,00NTRFREF//BANK//X\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 reference\nverdict findings 1\n', ''))

    def test_bad_account_m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE@\n:28C:1\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 account\nline 5 balance-tag 62M\nverdict findings 2\n', ''))

    def test_bad_account_seq(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE@\n:28C:1/2\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 account\nline 3 sequence\nverdict findings 2\n', ''))

    def test_bad_account_60m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:EXAMPLE@\n:28C:1\n:60M:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 2 account\nline 4 balance-tag 60M\nverdict findings 2\n', ''))

    def test_seq_unusable(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:A\n:28C:1/0\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:A\n:28C:2\n:60F:C260102EUR80,00\n:62F:C260102EUR80,00\n', ['file.txt']), (1, 'line 3 sequence\nverdict findings 1\n', ''))

    def test_rank_62m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1\n:60F:C260102EUR100,00\n:62M:C260101EUR100,00\n', ['file.txt']), (1, 'line 5 balance-tag 62M\nline 5 date-order\nverdict findings 2\n', ''))

    def test_cont_60f(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:5/1\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n$\n:20:REF\n:25:A\n:28C:5/2\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 10 balance-tag 60F\nverdict findings 1\n', ''))

    def test_unclosed_later(self):
        self.assertEqual(self.run_cli(b':20:A\n:25:A\n:28C:1/1\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n$\n:20:B\n:25:A\n:28C:2\n:60F:C260102EUR100,00\n:62F:C260102EUR100,00\n', ['file.txt']), (1, 'line 5 balance-tag 62M\nverdict findings 1\n', ''))

    def test_restart_same(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:12\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF\n:25:A\n:28C:1\n:60F:C260201EUR100,00\n:62F:C260201EUR100,00\n', ['--year-restart', 'file.txt']), (1, 'line 9 statement-number\nverdict findings 1\n', ''))

    def test_restart_99(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:12\n:60F:C991231EUR100,00\n:62F:C991231EUR100,00\n$\n:20:REF\n:25:A\n:28C:1\n:60F:C000101EUR100,00\n:62F:C000101EUR100,00\n', ['--year-restart', 'file.txt']), (1, 'line 9 statement-number\nline 10 date-order\nverdict findings 2\n', ''))

    def test_gap_mark(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:A\n:28C:2\n:60F:D260102EUR100,00\n:62F:D260102EUR100,00\n', ['file.txt']), (1, 'line 10 opening-gap stated D 100,00 EUR previous C 100,00 EUR\nverdict findings 1\n', ''))

    def test_gap_ccy(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:A\n:28C:2\n:60F:C260102USD100,00\n:62F:C260102USD100,00\n', ['file.txt']), (1, 'line 10 opening-gap stated C 100,00 USD previous C 100,00 EUR\nverdict findings 1\n', ''))

    def test_json_unreadable(self):
        self.assertEqual(self.run_cli(b'HELLO\n', ['--json', 'file.txt']), (2, '', 'unreadable tags\n'))

    def test_seq_gap(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n$\n:20:REF2\n:25:A\n:28C:2/0\n:60F:C260102EUR80,00\n:62F:C260102EUR80,00\n', ['file.txt']), (1, 'line 9 sequence\nline 10 opening-gap stated C 80,00 EUR previous C 100,00 EUR\nverdict findings 2\n', ''))

    def test_rank2_three(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1/1\n:60F:C260102EUR100,00\n:62M:C260101EUR90,00\n', ['file.txt']), (1, 'line 5 date-order\nline 5 closing-mismatch stated C 90,00 computed C 100,00 difference -10,00\nline 5 balance-tag 62M\nverdict findings 3\n', ''))

    def test_rank2_two(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1/1\n:60F:C260101EUR100,00\n:62M:C260101EUR90,00\n', ['file.txt']), (1, 'line 5 closing-mismatch stated C 90,00 computed C 100,00 difference -10,00\nline 5 balance-tag 62M\nverdict findings 2\n', ''))

    def test_field_60m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1\n:60M:C260101EUR100.00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 4 amount-form\nline 4 balance-tag 60M\nverdict findings 2\n', ''))

    def test_field_62m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:1\n:60F:C260101EUR100,00\n:62M:C260101EUR100.00\n', ['file.txt']), (1, 'line 5 amount-form\nline 5 balance-tag 62M\nverdict findings 2\n', ''))

    def test_field_60f(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:5/1\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n$\n:20:REF\n:25:A\n:28C:5/2\n:60F:C260101EUR100.00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 10 amount-form\nline 10 balance-tag 60F\nverdict findings 2\n', ''))

    def test_cross_date_form(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:A\n:28C:1\n:60F:C260102EUR100,00\n:62F:C260102EUR100,00\n$\n:20:REF2\n:25:A\n:28C:2\n:60F:C260101EUR100.00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 10 amount-form\nline 10 date-order\nverdict findings 2\n', ''))

    def test_cross_date_60m(self):
        self.assertEqual(self.run_cli(b':20:REF1\n:25:A\n:28C:1\n:60F:C260102EUR100,00\n:62F:C260102EUR100,00\n$\n:20:REF2\n:25:A\n:28C:2\n:60M:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 10 balance-tag 60M\nline 10 date-order\nverdict findings 2\n', ''))

    def test_seq_0_2(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:0/2\n:60F:C260101EUR100,00\n:62F:C260101EUR100,00\n', ['file.txt']), (1, 'line 3 statement-number\nverdict findings 1\n', ''))

    def test_num0_62m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:0\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n', ['file.txt']), (1, 'line 3 statement-number\nverdict findings 1\n', ''))

    def test_nope_62m(self):
        self.assertEqual(self.run_cli(b':20:REF\n:25:A\n:28C:NOPE\n:60F:C260101EUR100,00\n:62M:C260101EUR100,00\n', ['file.txt']), (1, 'line 3 statement-number\nverdict findings 1\n', ''))

