/* Native Java 8/Nashorn test: one hidden report window, large webcam over
 * the five-light board. Fixture images/data do not measure a live network.
 */
var nativeJava=Java,visualized=true;
Java={type:function(name){if(name==='org.contikios.cooja.Cooja')return {isVisualized:function(){return visualized;}};return nativeJava.type(name);},
  to:nativeJava.to,from:nativeJava.from,extend:nativeJava.extend,super:nativeJava.super};
var System=Java.type('java.lang.System');System.setProperty('btl.dashboard.test_hidden','true');
load('tools/camera_dashboard_model.js');load('tools/camera_dashboard.js');
var Swing=Java.type('javax.swing.SwingUtilities'),Runnable=Java.type('java.lang.Runnable');
var Frame=Java.type('javax.swing.JFrame'),Window=Java.type('java.awt.Window'),Label=Java.type('javax.swing.JLabel');
var Button=Java.type('javax.swing.JButton');
var Image=Java.type('java.awt.image.BufferedImage'),ImageIO=Java.type('javax.imageio.ImageIO'),File=Java.type('java.io.File');
var Color=Java.type('java.awt.Color'),Font=Java.type('java.awt.Font'),Bytes=Java.type('java.io.ByteArrayOutputStream'),Thread=Java.type('java.lang.Thread');
function assert(v,m){if(!v)throw new Error(m);}
function edt(fn){Swing.invokeAndWait(new Runnable({run:fn}));}
function flush(){edt(function(){});edt(function(){});}
function layout(c){if(typeof c.doLayout==='function')c.doLayout();if(typeof c.getComponents==='function'){var children=c.getComponents();for(var i=0;i<children.length;i++)layout(children[i]);}}
function labels(c,result){if(c instanceof Label)result.push(c);if(typeof c.getComponents==='function'){var children=c.getComponents();for(var i=0;i<children.length;i++)labels(children[i],result);}return result;}
function buttons(c,result){if(c instanceof Button)result.push(c);if(typeof c.getComponents==='function'){var children=c.getComponents();for(var i=0;i<children.length;i++)buttons(children[i],result);}return result;}
var observers=[],activeSim,warnings=[],dashboard,replacement,controls=[];
var gui={getSimulation:function(){return activeSim;},addObserver:function(o){observers.push(o);},deleteObserver:function(o){var i=observers.indexOf(o);if(i>=0)observers.splice(i,1);}};
var sim={getCooja:function(){return gui;}};activeSim=sim;
function warning(s){warnings.push(String(s));print('WARNING: '+s);}
var start=new Date(2026,11,5,10,12,13,123).getTime();
var fixture={session:'native-fixture',state:'ready',input_fresh:true,report_dir:'results/test_reports',
  camera:{right:7,left:0,ai_ms:279},edge_input:{right:7,left:0},
  camera_view:{session:'native-fixture',camera_session:'camera-fixture',frame:1,alive:true,has_image:true,enabled:true,
    mode:'LIVE INPUT',target:0,step:20,right:7,left:0,count_a:3,count_b:0,total:3,ai_ms:279},camera_view_fresh:true,
  stats:{commands:15,acks:15,failed:0,completed_gestures:3,completed_commands:15,completed_acks:15},lamps:{},
  latency:{session:'native-fixture',trial:3,number:3,frame:22,start_frame:10,expected:5,received:5,confirmed:5,complete:true,
    timing_source:'recognition',recognized_ms:start,input_sim_ms:120000,nodes:{}}};
for(var id=3;id<=7;id++){
  var delay=[650,672,659,687,665][id-3];fixture.lamps[id]={on:0,brightness:70,mode:0};
  fixture.latency.nodes[id]={seq:11+id-3,received:true,confirmed:true,receive_wall_ms:start+delay,
    receive_sim_ms:120000+delay,camera_to_node_ms:delay,network_ms:22,rtt_ms:id%2?44:68,hops:id%2?2:3};
}
function dashboards(){var all=Window.getWindows(),result=[];for(var i=0;i<all.length;i++)if(all[i].isDisplayable()&&String(all[i].getName())==='BTL_CAMERA_DASHBOARD')result.push(all[i]);return result;}
var preview=new Image(640,480,Image.TYPE_INT_RGB),g=preview.createGraphics();
g.setColor(new Color(38,60,76));g.fillRect(0,0,640,480);g.setColor(new Color(65,92,105));
for(var y=0;y<480;y+=40)g.drawLine(0,y,640,y);for(var x=0;x<640;x+=40)g.drawLine(x,0,x,480);
g.setColor(new Color(230,235,238));g.setFont(new Font('Dialog',Font.BOLD,20));g.drawString('CAMERA TEST FIXTURE',175,50);
g.setFont(new Font('Dialog',Font.PLAIN,15));g.drawString('Whole 640 x 480 image / no live camera',160,78);
g.setColor(new Color(130,219,102));var pts=[[210,360],[180,310],[145,260],[110,225],[90,190],[210,255],[205,190],[200,135],[195,100],[260,245],[260,175],[260,115],[260,80],[310,255],[315,190],[320,135],[325,110],[355,280],[375,230],[390,190],[400,170]];
var edges=[[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[17,18],[18,19],[19,20],[0,17]];
for(var e=0;e<edges.length;e++)g.drawLine(pts[edges[e][0]][0],pts[edges[e][0]][1],pts[edges[e][1]][0],pts[edges[e][1]][1]);
g.setColor(new Color(250,170,70));for(var p=0;p<pts.length;p++)g.fillOval(pts[p][0]-4,pts[p][1]-4,8,8);g.dispose();
var bytes=new Bytes();ImageIO.write(preview,'jpg',bytes);var jpeg=bytes.toByteArray();
try{
  dashboard=new CameraDashboard(sim,warning,function(key,session){controls.push([String(key),String(session)]);});
  // An image can arrive before the immutable status snapshot; it is retained.
  dashboard.updatePreview(jpeg,'camera-fixture',1);dashboard.update(fixture);flush();
  assert(dashboard.frame instanceof Frame,'Dashboard must be standalone JFrame');
  assert(!dashboard.frame.isVisible(),'Native test must keep window hidden');assert(dashboards().length===1,'Expected one report window');
  assert(dashboard.ui.previewImage!==null,'JPEG preview not decoded');assert(dashboard.ui.cards.length===5,'Expected five light cards');
  var visibleActions=buttons(dashboard.frame,[]).filter(function(b){return String(b.getText()||'').length>0;});
  assert(visibleActions.length===0,'Camera action toolbar must be removed');
  assert(String(dashboard.ui.cameraInfo.getText()).indexOf('ALL 5')>=0&&String(dashboard.ui.cameraInfo.getText()).indexOf('20')>=0,'Selected target/step are not visible');
  assert(warnings.length===0,'Unexpected native warning');
  function render(w,h,path){edt(function(){
    dashboard.frame.setSize(w,h);dashboard.frame.validate();layout(dashboard.frame);dashboard.ui.split.setDividerLocation(.56);layout(dashboard.frame);
    var all=labels(dashboard.frame,[]),foundIn=false,foundOut=false,foundTotal=false;
    for(var i=0;i<all.length;i++){
      var text=String(all[i].getText()||'');if(/^IN /.test(text))foundIn=true;if(/^OUT /.test(text))foundOut=true;if(/Cam -> Light 1: 650/.test(text))foundTotal=true;
      var metrics=all[i].getFontMetrics(all[i].getFont()),insets=all[i].getInsets(),needed=metrics.stringWidth(text)+insets.left+insets.right;
      if(text&&all[i].getWidth()>0)assert(needed<=all[i].getWidth()+1,'Clipped label: '+text+' at '+w);
    }
    assert(foundIn&&foundOut&&foundTotal,'Missing input/output/total');
    var content=dashboard.frame.getContentPane(),image=new Image(content.getWidth(),content.getHeight(),Image.TYPE_INT_RGB),graphics=image.createGraphics();content.printAll(graphics);graphics.dispose();
    assert(dashboard.ui.drawBounds!==null,'Camera image was not drawn');var b=dashboard.ui.drawBounds;
    assert(Math.abs(b.width/b.height-4/3)<.01,'Camera image was cropped/stretched');
    if(h>=800)assert(b.width>=400&&b.height>=300,'Report camera is too small: '+JSON.stringify(b));
    if(w>=1800)assert(b.width>=640&&b.height>=480,'Large desktop should show a large camera');
    var colored=0,green=0,samples=0;for(var py=0;py<image.getHeight();py+=4)for(var px=0;px<image.getWidth();px+=4){
      var rgb=image.getRGB(px,py)&0xffffff,r=(rgb>>16)&255,gg=(rgb>>8)&255,bb=rgb&255;samples++;if(rgb!==0)colored++;if(gg>r+20&&gg>bb+20)green++;
    }
    assert(colored>samples*.45&&green>20,'Native report render is blank');assert(ImageIO.write(image,'png',new File(path)),'PNG write failed');
  });}
  new File('results').mkdirs();render(1136,820,'results/dashboard_report_preview.png');render(1024,600,'results/dashboard_report_small.png');render(1920,1080,'results/dashboard_report_large.png');
  edt(function(){dashboard.frame.getRootPane().getActionMap().get('camera-e').actionPerformed(null);});assert(controls.length===1&&controls[0][0]==='e'&&controls[0][1]==='camera-fixture','Enable shortcut did not use visible camera session');
  edt(function(){dashboard.frame.getRootPane().getActionMap().get('camera-a').actionPerformed(null);});assert(controls.length===2&&controls[1][0]==='a','Keyboard action missing');
  fixture.camera_view_fresh=false;dashboard.update(fixture);flush();edt(function(){dashboard.frame.getRootPane().getActionMap().get('camera-e').actionPerformed(null);});assert(controls.length===2,'Stale camera accepted controls');
  fixture.camera_view_fresh=true;fixture.camera_view.has_image=false;dashboard.update(fixture);flush();assert(dashboard.ui.previewImage===null,'Missing image retained old live preview');
  fixture.camera_view.mode='LIVE - SLOW INFERENCE: no stale input';fixture.camera_view.target=5;fixture.camera_view.step=40;
  dashboard.update(fixture);flush();
  assert(String(dashboard.ui.cameraInfo.getText()).indexOf('LIGHT 3')>=0&&String(dashboard.ui.cameraInfo.getText()).indexOf('40')>=0&&String(dashboard.ui.cameraInfo.getText()).indexOf('SLOW INFERENCE')>=0,'Target/step/inference reason hidden');
  fixture.camera_view.mode='LIVE INPUT';fixture.camera_view.target=0;fixture.camera_view.step=20;
  fixture.camera_view.ui='separate';fixture.camera_view.has_image=true;dashboard.update(fixture);flush();
  edt(function(){dashboard.frame.getRootPane().getActionMap().get('camera-e').actionPerformed(null);});assert(controls.length===2,'Separate-camera fallback accepted dashboard controls');
  delete fixture.camera_view.ui;
  fixture.camera_view.has_image=true;dashboard.update(fixture);dashboard.updatePreview(jpeg,'camera-fixture',2);flush();
  dashboard.updatePreview(Java.to([1,2,3,4],'byte[]'),'camera-fixture',3);flush();assert(dashboard.frame.isDisplayable(),'Invalid JPEG closed the timing board');
  assert(dashboard.ui.previewImage===null,'Invalid JPEG must not look like a fresh older camera image');
  dashboard.updatePreview(jpeg,'camera-fixture',4);flush();
  fixture.latency.nodes[3].confirmed=false;fixture.latency.nodes[3].failed=true;fixture.latency.confirmed=4;fixture.stats.acks=14;fixture.stats.failed=1;fixture.stats.completed_acks=14;
  dashboard.update(fixture);flush();render(1136,820,'results/dashboard_report_lost_ack.png');assert(String(dashboard.ui.cards[0].ack.getText())==='RECEIVED / NO ACK','Lost ACK state missing');
  render(1024,600,'results/dashboard_report_small.png');
  var beforeSaveSize=dashboard.frame.getContentPane().getSize(),beforeSaveDivider=dashboard.ui.split.getDividerLocation();
  edt(function(){dashboard.saveReport();});var deadline=System.currentTimeMillis()+5000;
  while(!dashboard.lastReportPath&&System.currentTimeMillis()<deadline){Thread.sleep(40);flush();}
  assert(dashboard.lastReportPath&&new File(dashboard.lastReportPath).isFile(),'Save PNG did not create a report');
  var saved=ImageIO.read(new File(dashboard.lastReportPath));assert(saved.getWidth()>=1280&&saved.getHeight()>=960,'Saved report dimensions too small');
  assert(dashboard.frame.getContentPane().getSize().equals(beforeSaveSize),'Report export resized the live window');
  assert(dashboard.ui.split.getDividerLocation()===beforeSaveDivider,'Report export reset user camera size');
  ImageIO.write(saved,'png',new File('results/dashboard_report_export.png'));
  for(var n=0;n<25;n++){fixture.camera_view.ai_ms=n;dashboard.update(fixture);}flush();assert(String(dashboard.ui.source.getText()).indexOf('24.0 ms')>=0,'Latest snapshot not rendered');
  edt(function(){dashboard.ui.split.setDividerLocation(.65);});var divider=dashboard.ui.split.getDividerLocation();dashboard.update(fixture);flush();assert(dashboard.ui.split.getDividerLocation()===divider,'Status update reset user camera size');
  replacement=new CameraDashboard(sim,warning);replacement.update(fixture);flush();dashboard=replacement;assert(dashboards().length===1&&observers.length===1,'Reload leaked window/observer');
  activeSim=null;var savedObservers=observers.slice();for(var k=0;k<savedObservers.length;k++)savedObservers[k].update(null,null);flush();assert(dashboards().length===0&&observers.length===0,'Removal leaked report window');
  visualized=false;activeSim=sim;var noGui=new CameraDashboard(sim,warning);noGui.update(fixture);flush();assert(dashboards().length===0,'Headless opened report window');
  visualized=true;var manual=new CameraDashboard(sim,warning);manual.update(fixture);flush();edt(function(){manual.frame.dispose();});flush();manual.update(fixture);flush();assert(dashboards().length===0&&observers.length===0,'Closed window reopened');
  print('DASHBOARD_REPORT_SWING_PASS: large camera above five lights, no toolbar, keyboard controls, per-light timing, save PNG, stale/lost ACK, lifecycle');
}finally{if(dashboard)dashboard.close();if(replacement)replacement.close();flush();}
System.exit(0);
