from copy import deepcopy
import unittest
from front_end.news_supplyment.meti_history import extract_rows,HEADERS

class MetiHistoryTests(unittest.TestCase):
    def rows(self):
        header=[None]*22
        for column,label in HEADERS.items():header[column]=label
        def row(code,name,value):
            r=[None]*22;r[0]='2026000101';r[1]='202601';r[2]='03';r[3]='中東';r[4]=code;r[5]=name;r[8]=value
            return r
        return [[None]*22 for _ in range(3)]+[header,row(None,None,100),row('137','サウジアラビア',0),row('140','カタール',100)]
    def test_source_zero_is_preserved_but_absent_country_is_not_imputed(self):
        parsed=extract_rows(self.rows());values={r['component']:r for r in parsed['records']}
        self.assertEqual(values['saudi']['value'],'0')
        self.assertTrue(values['saudi']['explicit_source_zero'])
        self.assertNotIn('oman',values)
        self.assertEqual(values['qatar']['source_cell'],'I7')
    def test_suppressed_marker_is_not_zero(self):
        rows=self.rows();rows[-1][8]='X'
        parsed=extract_rows(rows)
        self.assertNotIn('qatar',[r['component'] for r in parsed['records']])
        self.assertEqual(parsed['omitted'][0]['source_marker'],'X')
    def test_wrong_unit_country_duplicate_or_negative_fails(self):
        changes=[lambda r:r[3].__setitem__(8,'ナフサ量（t）'),lambda r:r[-1].__setitem__(5,'オマーン'),
                 lambda r:r.append(deepcopy(r[-1])),lambda r:r[-1].__setitem__(8,-1)]
        for change in changes:
            rows=self.rows();change(rows)
            with self.subTest(change=change),self.assertRaises(ValueError):extract_rows(rows)

if __name__=='__main__':unittest.main()
