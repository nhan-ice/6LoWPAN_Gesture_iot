#!/usr/bin/env python3
"""Generate portable Contiki classic 3.0 Cooja configuration, Python >=3.4."""
from __future__ import print_function
import argparse, os, sys, xml.etree.ElementTree as ET

def add(parent,tag,text=None,**attrs):
    e=ET.SubElement(parent,tag,attrs)
    if text is not None:e.text=str(text)
    return e

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--topology',choices=['1hop','multihop','compact','multi'],default='multi')
    p.add_argument('--load',type=int,choices=[0,5,20,50],default=0)
    p.add_argument('--seed',type=int,default=101)
    p.add_argument('--data-seed',type=int,default=2026)
    p.add_argument('--noise',type=int,default=10)
    p.add_argument('--trials',type=int,default=60)
    p.add_argument('--target',choices=['cooja'],default='cooja')
    p.add_argument('--mock',type=int,choices=[0,1],default=0)
    p.add_argument('--trace',type=int,choices=[0,1],default=0)
    p.add_argument('--input',choices=['synthetic','camera'],default='synthetic')
    p.add_argument('--modern-gcc',action='store_true')
    p.add_argument('--contiki',default='../../..',help='path from firmware to Contiki; default works when project is under contiki/examples')
    p.add_argument('--output',default='scenario.csc')
    args=p.parse_args()
    if not 1<=args.trials<=10000 or not 0<=args.noise<=150:p.error('invalid trial/noise bounds')
    if not 0<=args.data_seed<=65535:p.error('data seed must fit uint16')
    if any(c.isspace() or c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_./:-' for c in args.contiki):p.error('use a simple Contiki path without spaces or shell syntax')
    base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output=os.path.abspath(args.output)
    root=ET.Element('simconf')
    sim=add(root,'simulation')
    multi=args.topology in ('multi','multihop')
    add(sim,'title','BTL integrated Contiki3 {0} load{1} seed{2}'.format(args.topology,args.load,args.seed))
    add(sim,'randomseed',args.seed);add(sim,'motedelay_us',1000)
    medium=add(sim,'radiomedium','org.contikios.cooja.radiomediums.UDGM')
    for name,value in [('transmitting_range',50.0),('interference_range',60.0),('success_ratio_tx',1.0),('success_ratio_rx',1.0)]:add(medium,name,value)
    roles=[('btlroot','rpl-root','RPL root'),('btledge','edge-camera' if args.input=='camera' else 'edge-mock','Flexible fingers + CoAP client'),('btllight','light-stub','Light /light/cmd')]
    if args.load: roles.append(('btltraffic','traffic','Background UDP'))
    idclass='org.contikios.cooja.contikimote.interfaces.ContikiMoteID'
    interfaces=['org.contikios.cooja.interfaces.Position','org.contikios.cooja.interfaces.RimeAddress','org.contikios.cooja.interfaces.Mote2MoteRelations','org.contikios.cooja.interfaces.MoteAttributes']+['org.contikios.cooja.contikimote.interfaces.'+s for s in ['ContikiMoteID','ContikiRS232','ContikiIPAddress','ContikiRadio','ContikiClock','ContikiLED']]
    for identifier,program,description in roles:
        mt=add(sim,'motetype','org.contikios.cooja.contikimote.ContikiMoteType')
        add(mt,'identifier',identifier);add(mt,'description',description)
        rel=os.path.relpath(os.path.join(base,'firmware',program+'.c'),os.path.dirname(output)).replace(os.sep,'/')
        add(mt,'source','[CONFIG_DIR]/'+rel,EXPORT='discard')
        # Each role has a distinct firmware. Force recompilation when parameters change.
        # Never run make clean here: it deletes already-loaded Cooja role symbols.
        command='make btl-clean-objects TARGET=cooja CONTIKI={1}\nmake {0}.cooja TARGET=cooja CONTIKI={1} BG_PPS={2} TEST_TRIALS={3} DATA_SEED={4} NOISE_LEVEL={5} MOCK_COMMANDS={6} TRACE_SAMPLES={7}'.format(program,args.contiki,args.load,args.trials,args.data_seed,args.noise,args.mock,args.trace)
        if args.modern_gcc:command+=' MODERN_GCC=1'
        add(mt,'commands',command,EXPORT='discard')
        for cls in interfaces:add(mt,'moteinterface',cls)
        add(mt,'symbols','false')
    # Coordinates and radio ranges from btl-6lowpan-contiki3, no host bridge.
    if multi:
        coords={1:(40,50),2:(0,50),3:(80,50),4:(120,50),5:(160,50),6:(80,90),7:(120,90),8:(160,90)}
    else:
        coords={1:(50,50),2:(35,50),3:(50,35),4:(65,50),5:(50,65),6:(40,60),7:(60,60),8:(65,65)}
    for ident in range(1,9 if args.load else 8):
        mote=add(sim,'mote')
        if args.target=='sky':add(mote,'breakpoints')
        pos=add(mote,'interface_config','org.contikios.cooja.interfaces.Position')
        for axis,val in zip(['x','y','z'],coords[ident]+(0,)):add(pos,axis,float(val))
        ids=add(mote,'interface_config',idclass);add(ids,'id',ident)
        add(mote,'motetype_identifier','btlroot' if ident==1 else 'btledge' if ident==2 else 'btltraffic' if ident==8 else 'btllight')
    camera=args.input=='camera'
    for cls,x,y,w,h in [('SimControl',0,0,300,180),('Visualizer',300,0,1100 if camera else 750,460 if camera else 340),('LogListener',0,465 if camera else 345,1050,320)]:
        pl=add(root,'plugin','org.contikios.cooja.plugins.'+cls)
        if cls=='Visualizer':
            cfg=add(pl,'plugin_config')
            if camera:add(cfg,'moterelations','true')
            skins=['IDVisualizerSkin','LEDVisualizerSkin','UDGMVisualizerSkin']
            skins+=['AttributeVisualizerSkin'] if camera else ['AddressVisualizerSkin']
            for skin in skins:add(cfg,'skin','org.contikios.cooja.plugins.skins.'+skin)
        for k,v in [('width',w),('height',h),('location_x',x),('location_y',y),('z',0)]:add(pl,k,v)
    pl=add(root,'plugin','org.contikios.cooja.plugins.ScriptRunner');cfg=add(pl,'plugin_config')
    script_files=['camera_latency.js','camera_view.js','camera_dashboard_model.js','camera_dashboard.js','camera_local.js'] if camera else ['metrics.js']
    scripts=[]
    for name in script_files:
        with open(os.path.join(base,'tools',name),encoding='utf-8') as f:scripts.append(f.read())
    add(cfg,'script','\n'.join(scripts))
    add(cfg,'active','true')
    for k,v in [('width',750),('height',450),('location_x',100),('location_y',100),('z',2)]:add(pl,k,v)
    ET.ElementTree(root).write(output,encoding='UTF-8',xml_declaration=True)
    # Windows' legacy console encoding may not contain the project path.
    encoding=sys.stdout.encoding or 'utf-8'
    print('Created '+output.encode(encoding,'backslashreplace').decode(encoding))
    print('Open this file in Contiki classic Cooja; allow firmware compilation.')
    print('Use measured APPLY hops; the 1hop layout does not guarantee one-hop RPL routes.')

if __name__=='__main__':main()
