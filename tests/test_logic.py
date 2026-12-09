"""Domain regression tests; fixtures are synthetic and never included in the live feed."""
import importlib.util,json,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('logic',Path(__file__).parents[1]/'public'/'logic.py');logic=importlib.util.module_from_spec(spec);spec.loader.exec_module(logic)
TODAY='2026-12-09'
class Rules(unittest.TestCase):
 def setUp(self):
  self.p=logic.fresh()
  self.news=[dict(id='science',category='Наука',title='TEST SCIENCE',source='TEST',date='2026-12-09',url='https://example.org/science'),dict(id='sport',category='Спорт',title='TEST SPORT',source='TEST',date='2026-12-08',url='https://example.org/sport')]
 def act(self,kind,**args): self.p=logic.mutate(self.p,dict(type=kind,**args),TODAY)
 def view(self,day=TODAY): return logic.view(dict(profile=self.p,news=self.news,day=day,today=TODAY))
 def test_birth_validation(self):
  for b in ['2027-01-01','1899-12-31','2001-02-29','2020-13-01','']:
   self.assertFalse(logic.birth_info(b,TODAY)['valid'])
  self.assertEqual(logic.birth_info('2000-12-10',TODAY)['ageText'],'25 лет')
  self.assertEqual(logic.birth_info('2000-02-29',TODAY)['zodiac'],'Рыбы')
  with self.assertRaises(ValueError): self.act('profile',name='Test',birth='2027-01-01')
 def test_interest_reorders_immediately(self):
  self.act('interest',topic='Спорт');v=self.view()
  self.assertEqual(v['list'][0]['id'],'sport');self.assertEqual(v['list'][0]['score'],5)
  self.act('interest',topic='Спорт');self.assertEqual(self.view()['list'][0]['id'],'science')
 def test_reaction_toggle_read_and_reset(self):
  self.act('interest',topic='Спорт');self.act('add_habit',name='TEST');self.act('save',id='science')
  self.act('vote',news=self.news[1],value=1);self.act('read',news=self.news[1]);self.act('read',news=self.news[1])
  self.assertEqual(self.view()['list'][0]['score'],13.4)
  self.act('vote',news=self.news[1],value=1);self.assertEqual(self.view()['list'][0]['score'],5.4)
  self.act('reset');self.assertEqual(self.p['interests'],['Спорт']);self.assertEqual(len(self.p['habits']),1);self.assertEqual(self.p['saved'],['science']);self.assertEqual(self.view()['list'][0]['score'],5)
 def test_habit_is_bound_to_day_and_profile(self):
  self.act('add_habit',name='Read');hid=self.p['habits'][0]['id'];self.act('habit',id=hid,day=TODAY)
  self.assertEqual(self.view()['completed'],1);self.assertEqual(self.view('2026-12-08')['completed'],0)
  self.act('habit',id=hid,day=TODAY);self.assertEqual(self.view()['completed'],0)
  self.assertEqual(logic.fresh()['habits'],[])
 def test_ritual_action_and_reload(self):
  self.assertIsNone(self.view()['tarot']);self.assertEqual(self.p['rituals'],{})
  self.act('tarot',day=TODAY);self.act('dice',day=TODAY);r=dict(self.p['rituals'][TODAY]);self.assertIn(r['dice'],range(1,7));self.assertIn(r['tarot'],range(6))
  self.p=json.loads(json.dumps(self.p));self.act('tarot',day=TODAY);self.act('dice',day=TODAY);self.assertEqual(self.p['rituals'][TODAY],r)
  self.assertIsNone(self.view('2026-12-08')['tarot']);self.act('dice',day='2026-12-08');self.assertIn('dice',self.p['rituals']['2026-12-08'])
 def test_rss_failure_and_validation(self):
  data=logic.parse_feeds(dict(feeds=[dict(source='Broken',xml='<bad>')],failed=['Offline']))
  self.assertEqual(data['items'],[]);self.assertEqual(data['failed'],['Offline','Broken'])
  item='<item><title>TEST ONLY</title><link>https://example.org/test</link><pubDate>Wed, 09 Dec 2026 10:00:00 GMT</pubDate><description><![CDATA[<b>TEST</b>]]></description></item>'
  xml='<rss><channel>'+item+item+item.replace('https://example.org/test','javascript:alert(1)')+'</channel></rss>'
  data=logic.parse_feeds(dict(feeds=[dict(source='TEST',xml=xml)]));self.assertEqual(len(data['items']),1);self.assertEqual(data['items'][0]['summary'],'TEST')
 def test_birthday_does_not_rank_news(self):
  before=self.view()['list'];self.act('profile',name='Test',birth='2000-01-01');self.assertEqual(before,self.view()['list'])
 def test_dispatch_returns_validation_error(self):
  result=json.loads(logic.dispatch(json.dumps(dict(op='mutate',profile=self.p,action=dict(type='profile',name='Test',birth='bad'),today=TODAY))))
  self.assertIn('error',result)
if __name__=='__main__': unittest.main()
