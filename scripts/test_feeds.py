import unittest, json, tempfile
from pathlib import Path
from unittest.mock import patch
import feeds as f

class Feeds(unittest.TestCase):
    def test_rss(self):
        feed="""<rss><channel><item><title><![CDATA[New & verified]]></title>
        <link>https://author.example/post-aaaaaabbbbbb?source=rss</link>
        <pubDate>Sun, 20 Dec 2026 20:00:00 GMT</pubDate></item>
        <item><title>bad</title><link>javascript:bad</link></item></channel></rss>"""
        with patch.object(f,'fetch',return_value=feed):
            out=list(f.medium())
            self.assertEqual(len(out),1)
            self.assertEqual(out[0]['date'],'2026-12-21')
            self.assertEqual(out[0]['url'],'https://author.example/post-aaaaaabbbbbb')
            old=dict(out[0],url='https://medium.com/@test/old-aaaaaabbbbbb',readerId='aaaaaabbbbbb')
            self.assertEqual(f.merge_articles([old],out),[old])
    def test_exact_profile(self):
        example="""<h4><a href="https://publisher.example/first">First headline</a></h4>
        Sep 12, 2026 | By <a href="/soumi-ganguly-1">Soumi Ganguly</a>
        <h4><a href="https://publisher.example/bad">Different profile</a></h4>
        Sep 12, 2026 | By <a href="/other">Soumi Ganguly</a>"""
        with patch.object(f,'fetch',return_value=example):
            self.assertEqual([x['title'] for x in f.profile(f.MUCK)],['First headline'])
    def test_znetwork(self):
        example="""<h2><a href="/znetarticle/article/">A new publication</a></h2>By Mahesh Ganguly, Soumi Ganguly October 30, 2026"""
        with patch.object(f,'fetch',return_value=example):
            self.assertEqual(next(f.profile(f.ZNET))['coauthor'],'Mahesh Ganguly')
    def test_author_feed_and_fallback(self):
        feed='<rss><channel><item><title>Example</title><link>https://znetwork.org/znetarticle/example/</link><pubDate>Fri, 30 Oct 2026 15:27:40 +0000</pubDate><creator>Mahesh Ganguly</creator></item></channel></rss><script>analytics</script>'
        with patch.object(f,'fetch',return_value=feed):
            self.assertEqual(f.znetwork()[0]['coauthor'],'Mahesh Ganguly')
        with patch.object(f,'fetch',side_effect=[OSError(),'<h2><a href="/znetarticle/example/">Long headline</a></h2>By Soumi Ganguly October 30, 2026']):
            self.assertEqual(f.znetwork()[0]['title'],'Long headline')
    def test_byline(self):
        example="""<rss><channel><item><title>New publication</title><author>Mahesh Ganguly and Soumi Ganguly</author>
        <link>https://www.hindustantimes.com/ht-insight/story.html</link><pubDate>2026-11-15</pubDate></item></channel></rss>"""
        with patch.object(f,'fetch',return_value=example):self.assertEqual(len(list(f.ht_insight())),1)
        with patch.object(f,'fetch',return_value=example.replace('Mahesh','Another')):self.assertEqual(len(list(f.ht_insight())),0)
    def test_paging_private_and_unrelated(self):
        def repo(i):return {'name':str(i),'id':i,'html_url':'https://github.com/Soumi19/'+str(i),'private':False,'owner':{'login':'Soumi19'},'created_at':'2026-11-15'}
        batches=[json.dumps([repo(i) for i in range(100)]),json.dumps([dict(repo(100),private=True),dict(repo(101),owner={'login':'other'}),repo(102)])]
        with patch.object(f,'fetch',side_effect=batches):
            rows=f.repositories()
            self.assertEqual(len(rows),101)
            self.assertEqual(rows[-1]['name'],'102')
    def test_safety(self):
        for x in ('javascript:alert(1)','https://bad.test@fake.test/','http://untrusted.test/','https://bad.test\\user/'):
            self.assertFalse(f.safe_url(x))
    def test_failure_keeps_snapshot(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(f,'DATA',Path(folder)),patch.object(f,'fetch',side_effect=OSError()),patch('builtins.print'):
            f.save('repositories',[{'name':'retained'}])
            f.save('discovered',[{'title':'existing'}])
            f.refresh()
            self.assertIn('retained',(Path(folder)/'repositories.json').read_text())
            self.assertIn('existing',(Path(folder)/'discovered.json').read_text())
if __name__=='__main__':unittest.main()
