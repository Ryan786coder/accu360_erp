from __future__ import unicode_literals
import unittest, daffy, accu360

@accu360.allow_regional
def test_method():
	return 'original'

class TestInit(unittest.TestCase):
	def test_regional_overrides(self):
		daffy.flags.country = 'India'
		self.assertEqual(test_method(), 'overridden')

		daffy.flags.country = 'Maldives'
		self.assertEqual(test_method(), 'original')

		daffy.flags.country = 'France'
		self.assertEqual(test_method(), 'overridden')