"""Sports Navi parser fixture (synthetic data)."""
from ecology_half_sister_common_navi import extract

def verify():
    s=('<title>競馬 - テスト データベース - スポーツナビ</title>'
       '<dt>性齢</dt><dd>牝</dd><dt>生年月日</dt><dd>2009年2月20日</dd>'
       '<dt>生産者</dt><dd>例牧場</dd><dt>産地</dt><dd>例町</dd>'
       '<div class="hr-horsePedigree__gen1st--sire"><a href="/keiba/directory/horse/2002100816/">父例</a></div>'
       '<div class="hr-horsePedigree__gen1st--dam"> 母例 </div>')
    assert extract(s,'テスト',2009,'母例')==('ok',('例牧場|例町','例牧場','例町'),'父例','母例')
    assert extract(s,'テスト',2010,'母例')[0]=='identity'
    assert extract(s.replace('例町','不明'),'テスト',2009,'母例')[0]=='no_code'
    assert extract(s,'テスト',2009,'別母')[0]=='mother'

if __name__=='__main__':verify()
