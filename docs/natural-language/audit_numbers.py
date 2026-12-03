"""Compare two LaTeX builds and their input trees.

With the English and Chinese files in the working layout use:
  python qa/audit_numbers.py --output qa/number-comparison.json

Else pass four explicit paths: --english-source, --english-build,
--chinese-source and --chinese-build. Source directories must contain main.tex.
Both build directories must contain the completed main.aux and main.toc.
Only Python's standard library is required. This is a reference/structure audit.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

LABEL = re.compile(r'\\label\{([^{}]+)\}')
THEOREMS = ('theorem', 'proposition', 'lemma', 'corollary', 'definition')
THEOREM_ENV = re.compile(r'\\begin\{(' + '|'.join(THEOREMS) + r')\}')
NUMERAL = re.compile(r'(?:[0-9]+|[A-F])(?:\.[0-9]+)*$')


def grouped(text, n=None):
    """Read adjacent balanced brace groups, preserving nested contents."""
    pos = 0
    groups = []
    while n is None or len(groups) < n:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos == len(text) or text[pos] != '{':
            break
        depth, start, pos = 1, pos + 1, pos + 1
        while depth and pos < len(text):
            if text[pos] == '\\' and pos + 1 < len(text) and text[pos+1] in '{}%':
                pos += 2
                continue
            depth += (text[pos] == '{') - (text[pos] == '}')
            pos += 1
        if depth:
            raise ValueError(f"Incomplete brace group: {text[start-1:start+65]}")
        groups.append(text[start:pos-1])
    return groups


def lines_from_source(base, file='main.tex'):
    path = base / file
    for no, row in enumerate(path.read_text().splitlines(), 1):
        row = re.split(r'(?<!\\)%',row,maxsplit=1)[0]
        for command in re.finditer(r'\\input\{([^}]+)\}',row):
            child = Path(command[1])
            if not child.suffix:
                child = child.with_suffix('.tex')
            yield from lines_from_source(base, child)
        yield str(path.relative_to(base)),no,row


def source_inventory(base):
    envs = Counter()
    label_locations = defaultdict(list)
    counts = Counter()
    proofs = 0
    for path, line, row in lines_from_source(base):
        for key in LABEL.findall(row):
            label_locations[key].append(f'{path}:{line}')
        envs.update(THEOREM_ENV.findall(row))
        proofs += row.count(r'\begin{proof}')
        if path != 'main.tex':
            for level in re.findall(r'^\s*\\(chapter|section|subsection|subsubsection)(\*?)\s*\{',row):
                counts[''.join(level)] += 1
    return {'theorem_environments':dict(envs),'proof_environments':proofs,'source_headings':dict(counts)},label_locations


def heading_files(directory, english):
    result=[]
    current=None
    for line in (directory/'main.toc').read_text().splitlines():
        if not line.startswith(r'\contentsline'):
            continue
        parts=grouped(line[len(r'\contentsline'):],4)
        if len(parts)!=4:
            raise ValueError(f'Unknown TOC form: {line[:90]}')
        kind,content,page,link=parts
        level_map = ({'section':1,'subsection':2,'subsubsection':3} if english else
                     {'chapter':1,'section':2,'subsection':3,'subsubsection':4})
        level=level_map.get(kind)
        if not level:
            continue
        number=link.split('.',1)[-1]
        if '*' in link or not NUMERAL.fullmatch(number):
            continue
        if level==1: current=number
        if not current: raise ValueError((number,link))
        result.append({'level':level,'number':number,'chapter':current,'page':page})
    return result


def build_labels(directory):
    labels={}
    for line in (directory/'main.aux').read_text().splitlines():
        if not line.startswith(r'\newlabel{'):
            continue
        label,raw=grouped(line[len(r'\newlabel'):],2)
        if label.startswith("tocindent"):
            continue  # AMS uses this control record for an indent dimension.
        args=grouped(raw)
        if len(args)<4:
            raise ValueError(f'Unexpected label structure: {line[:70]}')
        if label in labels: raise ValueError(f'Duplicate .aux label: {label}')
        labels[label]=dict(number=args[0],page=args[1],anchor=args[3])
    return labels


def normalize_number(label,entry,all_labels):
    number=entry['number'].strip('{}')
    if label.startswith(('sec:','subsec:','app:')) and entry['anchor'].startswith(('section.','chapter.','appendix.','subsection.','subsubsection.')):
        return entry['anchor'].split('.',1)[1] # ctex chapter numbers are Chinese in the printed counter.
    return re.sub(r'\\ref\s*\*?\s*\{([^}]+)\}',lambda m:all_labels[m[1]]['number'],entry['number']).strip('{}')


def family(label):
    prefix=label.split(':',1)[0]
    if prefix=='page': return 'page'
    if prefix=='eq': return 'equation'
    if prefix in ('thm','prop','cor','lem','def'): return 'theorem'
    return 'section'


def audit(english_source, english_build, chinese_source, chinese_build):
    e=build_labels(english_build); z=build_labels(chinese_build)
    eh=heading_files(english_build,True); zh=heading_files(chinese_build,False)
    e_source, e_loc = source_inventory(english_source)
    z_source, z_loc = source_inventory(chinese_source)
    key=lambda row:(row['level'],row['number'])
    e_order=list(map(key,eh));z_order=list(map(key,zh))
    counts=lambda rows:dict(Counter(r['level'] for r in rows))
    chapters={}
    for name in [r['number'] for r in eh if r['level']==1]:
        chapters[name]={'english':counts([r for r in eh if r['chapter']==name]),'chinese':counts([r for r in zh if r['chapter']==name])}
    exact=Counter(); diff=[]; missing=[]; page_only=[]; anchors=[]; aliases=[]
    for keyname, src in e.items():
        kind=family(keyname)
        if kind=='page':
            if keyname not in z: page_only.append(keyname)
            else: exact['page_key_present']+=1
            continue
        v=normalize_number(keyname,src,e)
        if keyname in z:
            w=normalize_number(keyname,z[keyname],z)
            if v==w: exact[kind]+=1
            else: diff.append({'key':keyname,'english':v,'chinese':w})
            continue
        target=[k for k,x in z.items() if family(k)==kind and normalize_number(k,x,z)==v and k not in e]
        targets=[row for row in zh if row['number']==v]
        info={'key':keyname,'number':v,'english_position':e_loc.get(keyname)}
        if len(target)==1: aliases.append(dict(info,chinese_key=target[0],chinese_position=z_loc.get(target[0])))
        elif kind=='section' and len(targets)==1: anchors.append(dict(info,chinese_heading=targets[0]))
        else: missing.append(info)
    bibliography=lambda directory: dict(re.findall(r'^\\bibcite\{([^}]+)\}\{([^}]+)\}', (directory/'main.aux').read_text(),re.M))
    eb=bibliography(english_build); zb=bibliography(chinese_build)
    return {
      'bibliography':{'english_count':len(eb),'chinese_count':len(zb),
         'missing_keys':sorted(set(eb)-set(zb)),'extra_keys':sorted(set(zb)-set(eb)),
         'different_numbers':[{'key':k,'english':v,'chinese':zb[k]} for k,v in eb.items() if k in zb and zb[k]!=v]},
      'english_source':e_source,'chinese_source':z_source,
      'numbered_headings':{'identical_order':e_order==z_order,'english':counts(eh),'chinese':counts(zh),
         'missing':sorted(set(e_order)-set(z_order)),'extra':sorted(set(z_order)-set(e_order)), 'chapters':chapters},
      'labels':{'english_count':len(e),'chinese_count':len(z),'same_key_and_printed_number':dict(exact),
         'different_numbers':diff,'missing_numbered_items':missing,'probable_label_aliases':aliases,
         'present_section_missing_source_label':anchors,'missing_page_locators':page_only,
         'chinese_only_keys':sorted(set(z)-set(e))}
    }


def main():
    root=Path(__file__).resolve().parent.parent
    parser=argparse.ArgumentParser(description=__doc__)
    for cli,default in [('english-source','english'),('english-build','english-build'),('chinese-source','repo/docs/natural-language'),('chinese-build','book')]:
        parser.add_argument('--'+cli,type=Path,default=root/default)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    out=audit(args.english_source,args.english_build,args.chinese_source,args.chinese_build)
    result=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
    if args.output: args.output.write_text(result)
    else: print(result,end='')
    headings=out['numbered_headings']; marks=out['labels']; bib=out['bibliography']
    if (not headings['identical_order'] or marks['different_numbers'] or marks['missing_numbered_items']
            or bib['missing_keys'] or bib['extra_keys'] or bib['different_numbers']
            or out['english_source']['theorem_environments'] != out['chinese_source']['theorem_environments']
            or out['english_source']['proof_environments'] != out['chinese_source']['proof_environments']):
        raise SystemExit(1)


if __name__=='__main__':
    main()
