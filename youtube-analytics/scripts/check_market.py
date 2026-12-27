import sys
if '--local' in sys.argv:
    from pathlib import Path
    import numpy as np, json,subprocess, imageio_ffmpeg as ff
    from scipy.signal import find_peaks
    def inspect(p):
        x=np.frombuffer(subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(p),'-vn','-ac','1','-ar','12000','-f','f32le','-']),dtype='<f4')
        if not len(x):return {}
        def level(z):return round(float(10*np.log10(1e-10+np.mean(z*z))),2)
        z=x[:len(x)//240*240].reshape(-1,240)
        spec=np.log1p(np.abs(np.fft.rfft(z*np.hanning(240),axis=1))*10)
        # Normalized spectral flux periodicity in a 60-160 bpm band. Not a genre label.
        ons=np.maximum(np.diff(spec,axis=0),0).mean(axis=1)
        ons-=ons.mean()
        ac=np.array([np.corrcoef(ons[k:],ons[:-k])[0,1] for k in range(19,51)])
        lag=19+np.argmax(ac)
        return dict(name=p.name,seconds=round(len(x)/12000,1),first10=level(x[:120000]),first60=level(x[:720000]),overall=level(x),pulse=round(3000/lag,1),strength=round(float(max(ac)),3))
    data=[]
    for p in Path('..').rglob('*.m4a'):
        try:data.append(inspect(p))
        except Exception as e:print(type(e).__name__)
    Path('audio.json').write_text(json.dumps(data,ensure_ascii=False))
    import urllib.request,concurrent.futures
    Path("thumbs").mkdir(exist_ok=True)
    def get(i):
        try:
            url='https://i.ytimg.com/vi/'+i+'/mqdefault.jpg'
            with urllib.request.urlopen(url,timeout=8) as r:
                if r.headers.get_content_type()=='image/jpeg':Path("thumbs/"+i+".jpg").write_bytes(r.read())
        except Exception:pass
    with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(get,["-7prltTc_80","-EdRTo61T84","-btuQsCiyfc","-c9VEfIa8l8","01cvr13d43k","05zqPquByS0","0F4_ATm4ZZ4","0oHboHuI5ME","14xQL0USngM","1DW0tMJ9O8s","1NciSfW2HmI","1P9mH1CxtDQ","1PPbWFBxmXQ","1QS9jbvlEU8","1gQuSdoN1nA","1hYlF-t1rx8","1qHbSRytT54","1sdaLjMN7Sg","2-fbuL-5iPs","2GHTnWV50C0","2LowMTP8ny0","2Ls1pzNi_ZM","3abI3SrRLLQ","3kWGhOqErG0","3reATMfgSPI","3xzySqYNKkA","4--GGs4k71Y","4McFHu-4c1k","4VCD0pkH5EA","4gMVT0iNvaE","53VgNxEhGZo","5iKTh11xRwA","5tMdvZvKWYs","6LovLmYwuWA","6uQat16FM7c","6wWu5s0EJkk","7-rL_MGWctQ","7VoDJPwXaYo","7maJOI3QMu0","8fBO6W3M2tI","90rkfvVZWpY","9Kj3Rh_dghQ","AnSKDnk1IsU","D5oqwf55TPc","Dp2OqbNz9yQ","Drr-Ho73pco","DzKEcE3KkFA","F8sNciNtd9c","FXtFz4w8gb8","FtQCYJeSkTM","H3y_QxNncs0","H4exkCFGorI","HjQMJiDC_Nc","HvNonNc5Oxg","IADMkx37e4s","JycLbqEFh6c","K77jrcmXqIg","ML11rWzQgRI","MzM0jXRuUhs","NCNZumeFdNg","NPIsXsrd9W0","NfFnOw343tE","O1DYWaqW0KA","PV-q5cZ4laY","Q-gQ5zaLLG0","QFSr1WFh_bU","QzdUKsjxZAY","RCQmapr_1z0","RjMWmAdw9OU","Rpo6PkhJwZQ","SkzJWNucspA","SubsJvp716Q","TonvAyIrikQ","U44qKaKpAMk","UNll41WfYyY","VS8s2kxMr-w","WgNiZN18Lig","YdzsLan8ssw","ZBHTd3WU2To","_K-4jAjeLcA","_u42eRv3Yxg","ajyd-nuJA-0","b0b76edtU7I","bddTfyIwwxw","ccti-6ijn1c","dMKKpDMxOIE","eyu0d1x5TMs","fZ7bhk0fPn8","fZW3R9twM5k","g1beUcx_ZKc","hLcMvnOMDJY","hZLVePYp9Z0","izrsX02z1T8","kauCHufEci0","khfAl7HSuCI","kprhKCEcWWU","kzwDWMDqAQo","lzg_RkwyLDw","m9EUuy03h_I","m_N9qnxEtNA","n5uKZeluAuA","nBIWhEUmnzw","nOGC0TrNAyY","pOQSAHffc70","pdSDzQVDYXk","rpX6ybYSd-g","skLcSJjX5TQ","uY9p4z__e7w","ucKb3ZLft5Q","uswhNpC06yY","uzwvOGQHH1o","vFJuk4U-V7Q","vTxsWHmfrSY","wENKL4CGeeA","xUmmX_xBTDM","xxEADM3Z0DU","yf5NOyy1SXU","zSaMuPBWHNM","bTvI4ELkS_E","qDFPJU7P2G4","_taa6lss3NE","j_j51qlKnHo","kpBkO6BUmxE","a1nWeekzqSY","Y-ekKcQc8u8","XUjfvRaY7Uw","fZzS5iLNUto","y62AhKLqTjs"]))
    sys.exit()
from fetch_youtube import build, build_credentials, parse_iso_duration
import datetime as dt
import json
from pathlib import Path

yt = build('youtube','v3',credentials=build_credentials())
now=dt.datetime.now(dt.timezone.utc)
since=(now-dt.timedelta(days=30)).strftime('%Y-%m-%dT%H:%M:%SZ')
def batched(resource, ids, parts):
    ids=sorted(set(ids))
    for i in range(0,len(ids),50):
        yield from resource().list(id=','.join(ids[i:i+50]),part=parts,maxResults=50).execute(num_retries=2)['items']


ids=["UC--kRcFK7lGbVuBk1ue4-0g","UC-AIbrG5v33x2UgX1Bh7uuQ","UC-DdrNa4iTlQrlpGIVOfKWw","UC0T1nP2S3S6uFTd0-Z36TNg","UC0mq5_zrAtGyLA9ycDyfxZQ","UC1CALPthx1XM7FCtsxkBKAg","UC1cxy8Rt5dKOIyWfZyEhw-A","UC26KLe5g2MEVsQx3jvhorWQ","UC2MsUgoO4oYta_FKdM-vNPw","UC34I3gBLIflA_EdmLIVV8kw","UC3Nmv2-J_bWBjBJbhxzi8zA","UC3Vw9Jprm7t8t6Bck4T_4rA","UC3gbuLUDIX_R_VWWNZxGpyQ","UC41DGvluP1h7w1J39FKoQaQ","UC4IDLsjmx-i08zn4i4WI6Lw","UC4QgInPW75ofFEpFDQRAndA","UC4k4uSMuFmFiYImKElLCUyw","UC5a1px5I2AhXqJHTE2OEexw","UC7g1kt61_95kyLMKAiX6w7A","UC7qRVH7ntYSALUtEXSwzjiA","UC7y_aajH8LnV1LVfr7d6ZtA","UC8-rKQSlpnB8fEn7P_tBYug","UC8HMaVrK37B1q1eyKnbRZgQ","UC8d00AonYneSmdqyg1o1OEg","UC99H63YCnr0Zw0msWD0dUZA","UC9SzcAu6vsrYmW5_40AQbhw","UC9_JligPtBXUn3F62ntuRrw","UC9kWmNf8z7dzbGDPWeI-6rQ","UCA6VhKiMSKRtrnuOFBE9_tA","UCCHtRXNOX47cRCGkkLloQPg","UCCHzmSw6rQK96Swx68PBAtA","UCCc2YH8QLrkvM1I3Vm_iNzA","UCCuu36uD9WQiA-oGNPsytow","UCCv4M-2OqeEk0cScEUaVFKw","UCD6dJ-a4UrXm5eT2qINJLFQ","UCDj_WJiAki1GcdmGmFTvYOg","UCEY1z-CjMRxLYNOzqm-8INQ","UCFBB5iEYZCvRJTpg9ButZwQ","UCFC1RW4aLVaHMDmdsYOPA3g","UCFClNxJ03QoYx4LKqesHipw","UCGOEDtSqYj4UL4P6K_1mS2g","UCHGzWol9V0kDi9rQo-lMsvw","UCHhDMxu5xfyuKvxgzibzCwQ","UCHwYPj1n3UmG32KA9HZaESQ","UCIPqsAU0e6sx8W8qT9BXCQQ","UCIU7WKUT2gmYKS5Dv7LtOKQ","UCIda3i6brH7-RC0rwWi2vDg","UCIf_xEn5xgsmPcowZulegiQ","UCJHbq1-KkW6BZjKDXXszJUA","UCJVg5AerK3YUHxIdkDTTJFw","UCJYZK7vwbqrE6L0MVfW5kYQ","UCKEmLmdbD1a9s88MdCM3cJw","UCKHZWI8unm3ViNHLPimeoZA","UCKvXO08O4n0e-qRIAUsLYSQ","UCKwBSS0a8Xcaqbjj0YxQ_lw","UCLO9ERNZQvpPdLMIIGt1tBg","UCMSILgv1rRb7tDqKcjAJU4g","UCN2nk_jYRG89KKiKZ9Gf1iQ","UCN7k46yc0suAP2lchnvdHDg","UCNeiRCpm2XZykMl2uNOVLCA","UCNyq2Tc8pRE82iyNUJQ_VLg","UCO_ntLXv2PPxbGPBc3vwkIA","UCOhKvStjjAPJu_0rx8zCtEw","UCQHN9l_RpH_nO3m0Ky7v0pA","UCQdg-aZ3AdTeqZFZDdqYTmw","UCQm_gdJgSnimxXrgrp8Cl1g","UCQulW234_mQ3hjZhqvbmkAw","UCRFVZMCGXAR3_U5Vf2q3SVA","UCR_43cNR4FVzpYxffeETmTw","UCUX4Gzp247E-2p1RxIqK3dA","UCVCWWOZ7r7HDcJp-kadEXWw","UCVHiIhHeh4Ue0A0PQR7INWA","UCV_XGIliujfhDUfTjEl4mug","UCWvNjRZmxIrOAiaiuZEcW4A","UCXHB10IoK3OBPgKGvoPSCpw","UCXNtL_HCiiwq4lNB5kUg5ww","UCXUxZKwgL76ZfCvMW2aO_Pg","UCXpW3AzlooQz0_Ipo3_26lw","UCYxD_B7K68tTdwYDSvNDcjg","UCYyqYmUycIIlXd56pRzbt_Q","UCZymslGF-eqBwZNA7KDfxXA","UC_N6meYxUpWFc1WCFsPrZkQ","UC_kibnS1qwA-Kanpu66J_cA","UC_r60as74Z5pPPxvkTEwk0w","UCaZz5jaIjNJH9Dl654bggfg","UCb9rf1eoFwvZR9uw_8lKfoQ","UCbz9QtFdV277ngbyXwTYAfQ","UCdAiD0qR7RNsN1VKd68bv9g","UCdwPmDNIJTfXRI08DgrTMyQ","UCeJfoUjFcEBj62NAxGy3r2Q","UCemYi9fNivo3U07LMlbUxlA","UCf4me1iD75cMJFsdDd2UKug","UCfJ4pDGSOxKNYgtw9fXbVSw","UCfJMyLEBXZcTfXraM1VwI-Q","UCfYfdWNIzbX1-7k7HN61DPQ","UCf_tWp44lcX-JZ_UfAHxqnw","UCg0wEBXS4RJ3Y_9zdvQ8C-w","UCgKKdmb3ozHI4p0qmbCtosA","UCgsWLNs1eAzIsFVIvhf6ZPA","UCgt6FLiqqLollv9QcanZB4A","UChLMzW0Ihw3zBYr5MN5tdUA","UChzDf7NmnHItj1Mbgi6mHKA","UCi-YGrGf4GsuUbCgMtwnDUQ","UCizP-DBYdn_y-2-sIA6jRow","UCjp9fWKbSS5F35r4U423rXg","UCjs5q7pY736Uxf4xFLC9_0Q","UCkOFIm-46gQKY-RH7SzIZKg","UCkUszmKRVfdTgMBlT1azpcA","UCkdrewvrzuezj34vf2hBzaA","UCkfReI886o93_jhj118Qpww","UCkl99dgvS3prx-nNKXgRDkQ","UClhMWZjJ_g7HGvEuAaYae0g","UCltxfIzWpgt11T2vc510t_Q","UCmgVwl8gF3j4LpO3Wg6ksfw","UCmnKQKFXkcCVdgII1PvQjEQ","UCnO7Llu9og8Cu18gjpG83zA","UCnvkj3rYyceOv67t59doRuw","UCnxHN_NxgFCrRVJipRm_mgA","UCoQ1yoEW_wAc9lv_uB9-_-A","UCoXsL8S7iKWlAKnqYKgtTww","UColMVQ03eSCE2eD685KY0yQ","UCpFYGeIcTK6PbRYLCoSf8IQ","UCpue1_OAxR3wVEzscj10OXg","UCpzrojBOYlVBXP8Xk2uRDHA","UCqA4NrTn0zdYqwCTNho4j5g","UCq_rP5dxpnmvvw6tUxJsZMw","UCrg64dR2Vlqoxefa5dBgUAw","UCs2mWk8yCx9jaXQCsyew5oQ","UCsRCvyZJ-WtdGMHvwOz0oFQ","UCt42gM1rFERzr39yABcMEGg","UCtFEnzTpx5i99VyOBpaKNDA","UCtGZOSCIJZEsosKYrAv7muw","UCtd11Sq-i7y8SjhTLlBodRg","UCtqHB1fTPvoXEZNQDoMPg3g","UCtsNIteCKjOH2BqXzhuXqMg","UCvZiS4oROUrNFa7mOMi01TQ","UCwhcB9gApqAlfBBLbSpoOEA","UCwlB09H0lOu4JEgHsXL1AcQ","UCy6ih75HsVIshNZad8Pyl4Q","UCyvQ35p0INP85Kx0x5dtDVQ","UCzKI0fdSK9jG20OVXwS8e1w","UCzR7m51qFMdDlyGd7euavHw","UCzeQ27bJ0n6_LLSfTCJ8HxA"]
clips=[]
for c in batched(yt.channels,ids,'contentDetails'):
    r=yt.playlistItems().list(playlistId=c['contentDetails']['relatedPlaylists']['uploads'],part='contentDetails',maxResults=50).execute(num_retries=2)
    clips.extend(x['contentDetails']['videoId'] for x in r['items'])
samples=[]
for v in batched(yt.videos,clips,'snippet,statistics,contentDetails'):
    s=v['snippet']
    samples.append(dict(id=v['id'],channel=s['channelId'],name=s['channelTitle'],title=s['title'],date=s['publishedAt'],seconds=parse_iso_duration(v['contentDetails'].get('duration','')),views=int(v['statistics'].get('viewCount',0))))
Path('all_siblings.json').write_text(json.dumps(samples,ensure_ascii=False))
