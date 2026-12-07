#!/usr/bin/env python3
"""Optional offline aggregation of genuine ScriptRunner logs, stdlib only."""
from __future__ import print_function
import argparse,csv,glob,os
def parse(path):
    row={'file':path};lines=[]
    with open(path,encoding='utf-8',errors='replace') as f:lines=f.readlines()
    for line in lines:
        if 'SUMMARY,' in line:
            a=line[line.index('SUMMARY,'):].strip().split(',')
            for i in range(1,len(a)-1,2):row[a[i]]=a[i+1]
        for name in ['RTT','APPLY_DELAY','E2E_SUCCESS']:
            if line.startswith(name+','):
                a=line.strip().split(',')
                for col,val in zip(['mean_ms','p95_ms','max_ms'],a[1:]):row[name+'_'+col]=val
        if ',BTL,CFG,' in line:
            a=line[line.index('BTL,CFG,'):].strip().split(',')
            for col,val in zip(['load_pps','trials_config','data_seed','noise','mock'],a[2:]):row[col]=val
    row['complete']=row.get('complete','false')
    return row
def main():
    p=argparse.ArgumentParser();p.add_argument('logs',nargs='+');p.add_argument('--output',default='summary.csv');a=p.parse_args()
    paths=[]
    for pattern in a.logs:paths.extend(glob.glob(pattern))
    if not paths:p.error('no matching logs')
    rows=[parse(p) for p in sorted(set(paths))]
    fields=['file','complete','load_pps','data_seed','noise','mock','trials','commands','recognition_accuracy_pct','confirmed_success_pct','applied_pct','correct_gesture_all_confirmed_pct','group_success_pct','state_errors','RTT_mean_ms','RTT_p95_ms','RTT_max_ms','APPLY_DELAY_mean_ms','APPLY_DELAY_p95_ms','E2E_SUCCESS_mean_ms']
    with open(a.output,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
    print('Wrote '+os.path.abspath(a.output))
    for row in rows:
        if row['complete']!='true':print('INCOMPLETE: '+row['file'])
if __name__=='__main__':main()
