"""Reproducible illustrative benchmark; not a representative language corpus."""
import csv
import platform
import statistics
import sys
import time
from pathlib import Path
from lace_core import get_profile

SAMPLES = {
    'zh': '科學研究需要時間，也需要耐心。人們在不同的地方生活、學習和工作，使用不同的語言來理解同一個世界。今天我們討論如何讓電腦更有效地處理中文，並且保留每一個字符原來的身份。這不是要放棄國際標準，而是讓每個人都能用自己的語言思考。\n科学研究需要时间，也需要耐心。语言不应该成为学习知识的障碍。我们希望计算机可以尊重不同的文字，同时保持数据的完整性。\n',
    'fr': 'La recherche scientifique exige du temps et de la patience. Chaque langue possède sa propre histoire, ses nuances et sa manière de décrire le monde. L’objectif est de préserver l’identité des caractères tout en réduisant le coût de leur représentation. À l’école comme au laboratoire, un système ouvert devrait accueillir les différences : cœur, œuvre, été, Noël, où, français.\n',
    'ru': 'Научное исследование требует времени и терпения. Каждый язык имеет свою историю, свои особенности и способы описания мира. Мы хотим сохранить все символы и сделать обработку текста более эффективной. Международный стандарт помогает людям обмениваться знаниями, а локальная среда может учитывать особенности их языка. Ёж, съёмка, подъём, ещё.\n',
    'bpmf': 'ㄎㄜ ㄒㄩㄝˊ ㄧㄢˊ ㄐㄧㄡˋ ㄒㄩ ㄧㄠˋ ㄕˊ ㄐㄧㄢ ㄏㄢˋ ㄋㄞˋ ㄒㄧㄣ。ㄨㄛˇ ㄇㄣ˙ ㄒㄧ ㄨㄤˋ ㄇㄟˇ ㄧ ㄍㄜˋ ㄖㄣˊ ㄉㄡ ㄋㄥˊ ㄩㄥˋ ㄗˋ ㄐㄧˇ ㄉㄜ˙ ㄩˇ ㄧㄢˊ ㄒㄩㄝˊ ㄒㄧˊ。\nㄅㄆㄇㄈ ㄉㄊㄋㄌ ㄍㄎㄏ ㄐㄑㄒ ㄓㄔㄕㄖ ㄗㄘㄙ ㄧㄨㄩ ㄚㄛㄜㄝ ㄞㄟㄠㄡ ㄢㄣㄤㄥㄦ。\n',
    'ko': '과학 연구에는 시간과 인내가 필요합니다. 모든 언어에는 고유한 역사와 표현 방식이 있습니다. 우리는 각 문자의 정체성을 유지하면서 컴퓨터가 글을 더욱 효율적으로 처리할 수 있기를 바랍니다. 서로 다른 언어를 사용하는 사람도 자신의 언어로 배우고 생각할 수 있어야 합니다. 한글과 한글, ㄱㄴㄷ, ㄋㄧˇ ㄏㄠˇ.\n',
    'mixed': '中文與简体中文 — français, cœur, ÉTÉ — Русский язык, ёж — العربية — 日本語 — ไทย — 🧬 𠮷 — Python: print("Hello")\n',
}


def rate(fn, n, rounds=5):
    fn()
    times=[]
    for _ in range(rounds):
        start=time.perf_counter(); fn(); times.append(time.perf_counter()-start)
    return round(n/statistics.median(times)/1e6, 3)


def main():
    print('Python:',sys.version.split()[0], '| platform:',platform.platform())
    print('Five timed runs (median), one warmup. Code points/sec, not bytes/sec.')
    rows=[]
    for sample, seed in SAMPLES.items():
        text=seed*300
        baseline=len(text.encode('utf-8'))
        codecs=[(c,lambda s,c=c:s.encode(c),lambda b,c=c:b.decode(c)) for c in ('utf-8','utf-16-le','utf-32-le')]
        for lang in ('zh','fr','ru','bpmf','ko'):
            p=get_profile(lang)
            codecs.append(('lace-'+lang,p.encode,p.decode))
        for name,enc,dec in codecs:
            data=enc(text)
            assert dec(data)==text
            row=dict(sample=sample,codec=name,codepoints=len(text),bytes=len(data),bytes_per_codepoint=round(len(data)/len(text),6),saving_vs_utf8_pct=round(100*(1-len(data)/baseline),4),encode_Mcp_s=rate(lambda:enc(text),len(text)),decode_Mcp_s=rate(lambda:dec(data),len(text)))
            rows.append(row)
    writer=csv.DictWriter(sys.stdout,fieldnames=rows[0].keys())
    writer.writeheader(); writer.writerows(rows)
    dest=Path(__file__).resolve().parents[1]/'examples'/'benchmark_results.csv'
    with dest.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)

if __name__ == '__main__':
    main()
