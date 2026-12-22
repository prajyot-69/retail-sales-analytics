import unittest
from analysis import generate_orders, clean_orders, summarize

class TestRetail(unittest.TestCase):
    def test_unique_orders_and_zero_non_sales(self):
        df=clean_orders(generate_orders(n=100))
        self.assertEqual(len(df),100)
        self.assertTrue(df.order_id.is_unique)
        self.assertTrue((df.loc[df.status!='completed','net_sales_inr']==0).all())
    def test_sql_reconciles_to_pandas(self):
        df=clean_orders(generate_orders(n=120))
        for table in summarize(df):
            self.assertAlmostEqual(table.revenue.sum(),df.net_sales_inr.sum(),places=2)
if __name__=='__main__':
    unittest.main()
