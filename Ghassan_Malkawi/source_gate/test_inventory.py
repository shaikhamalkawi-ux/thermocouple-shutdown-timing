import unittest
from inventory import inventory
class Tests(unittest.TestCase):
    def test_csv(self):
        a=inventory(b'time,temp,state\n0,20,1\n1,22,0\n2,23\n')
        self.assertEqual((a['nonblank_data_records'],a['ragged_records']),(3,1))
        self.assertTrue(a['admission'].startswith('HOLD'))
    def test_html(self):
        with self.assertRaises(ValueError): inventory(b'<!doctype html>Access denied')
    def test_empty(self):
        with self.assertRaises(ValueError): inventory(b'')
if __name__=='__main__': unittest.main(verbosity=2)
