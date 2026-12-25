"""Offline, non-submitting tests against the website entry point."""
import contextlib
import functools
import http.server
import json
import threading
import unittest
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

class WebsiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(ROOT)))
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.base=f'http://127.0.0.1:{cls.server.server_port}'
        cls.pw=sync_playwright().start()
        launch={'headless': True, 'args':['--no-sandbox']}
        cls.browser=cls.pw.chromium.launch(**launch)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close();cls.pw.stop();cls.server.shutdown();cls.server.server_close()
    def test_pages_and_internal_links(self):
        for path in ROOT.glob('*.html'):
            with self.subTest(page=path.name):
                doc=html.parse(str(path))
                self.assertEqual(len(doc.xpath('//h1')),1)
                ids=doc.xpath('//*[@id]/@id');self.assertEqual(len(ids),len(set(ids)))
                self.assertTrue(doc.xpath('//a[@href="#main"]'))
                for href in doc.xpath('//a/@href | //link[not(@rel="canonical")]/@href | //script[@src]/@src | //img/@src'):
                    parts=urlsplit(href)
                    if parts.scheme or parts.netloc: continue
                    target=ROOT/(parts.path.lstrip('/') if parts.path else path.name)
                    if target.is_dir(): target=target/'index.html'
                    self.assertTrue(target.exists(),f'{path.name}: {href}')
                    if parts.fragment and target.suffix=='.html':
                        self.assertTrue(html.parse(str(target)).xpath('//*[@id=$id]',id=parts.fragment),f'{path.name}: {href}')
    def test_mobile_and_desktop_layout(self):
        for width in [320,375,390,430,431,480,768,1024,1440]:
            page=self.browser.new_page(viewport={'width':width,'height':900}, reduced_motion='reduce')
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(self.base)
            self.assertEqual(page.locator('h1').count(),1)
            self.assertFalse(page.evaluate('document.documentElement.scrollWidth > innerWidth'),f'overflow at {width}')
            if width<=950:
                menu=page.get_by_role('button',name='Menu')
                brand=page.locator('.header .brand').bounding_box();box=menu.bounding_box()
                self.assertLess(box['y'],brand['y']+brand['height'],f'menu wrapped below logo at {width}')
                self.assertTrue(menu.is_visible()); menu.click()
                self.assertEqual(menu.get_attribute('aria-expanded'),'true')
                page.keyboard.press('Escape')
                self.assertEqual(menu.get_attribute('aria-expanded'),'false')
            else:
                self.assertTrue(page.get_by_role('navigation',name='Main navigation').is_visible())
            self.assertFalse(errors)
            page.close()
    def test_complete_discovery_and_mock_delivery(self):
        page=self.browser.new_page(viewport={'width':390,'height':820},reduced_motion='reduce')
        captured=[]
        page.route('https://api.web3forms.com/submit',lambda route:(captured.append(route.request.post_data_json),route.fulfill(status=200,headers={'access-control-allow-origin':'*'},json={'success':True})))
        page.goto(self.base)
        page.locator('#contact').scroll_into_view_if_needed()
        page.get_by_role('button',name='Continue to technology').click()
        self.assertTrue(page.locator('#f-name').is_visible())
        page.locator('#f-name').fill('Test User')
        page.locator('#f-email').fill('test@example.invalid')
        page.locator('#f-org').fill('Test SME')
        page.locator('#f-business').fill('A local professional services company.')
        page.get_by_role('button',name='Continue to technology').click()
        self.assertTrue(page.locator('#f-primary').is_visible())
        page.locator('#f-primary').fill('Microsoft Outlook for customer enquiries and Excel for tracking.')
        page.get_by_role('button',name='Continue to goals').click()
        self.assertTrue(page.locator('#ecosystem-error').is_visible())
        page.get_by_label('Microsoft 365 (Outlook, Teams, SharePoint)').check()
        page.get_by_role('button',name='Continue to goals').click()
        self.assertTrue(page.locator('#f-msg').is_visible())
        page.get_by_role('button',name='← Back').click()
        self.assertEqual(page.locator('#f-primary').input_value(),'Microsoft Outlook for customer enquiries and Excel for tracking.')
        page.get_by_role('button',name='Continue to goals').click()
        page.get_by_label('Not sure yet — help us identify opportunities').check()
        page.locator('#f-msg').fill('Reduce manual copy and paste.')
        page.get_by_label('I have read the privacy notice.').check()
        page.get_by_role('button',name='Send questionnaire & choose a time').click()
        page.locator('#enquiry-success').wait_for(state='visible')
        self.assertFalse(page.locator('.progress').is_visible())
        self.assertFalse(page.locator('#form-intro').is_visible())
        self.assertEqual(len(captured),1)
        self.assertEqual(captured[0]['organisation'],'Test SME')
        self.assertIn('Microsoft',captured[0]['primary_applications'])
        self.assertEqual(page.get_by_role('link',name='Choose a consultation time').get_attribute('href'),'https://cal.com/boundverity/30min')
        page.close()
    def test_no_js(self):
        page=self.browser.new_page(java_script_enabled=False,viewport={'width':390,'height':820})
        page.goto(self.base)
        self.assertTrue(page.locator('#f-name').is_visible())
        self.assertTrue(page.locator('#f-primary').is_visible())
        self.assertTrue(page.locator('#f-msg').is_visible())
        self.assertTrue(page.locator('#f-submit').is_visible())
        page.close()
if __name__=='__main__':
    unittest.main(verbosity=2)
