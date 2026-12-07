/* Report layout: a large camera above the five-light timing board.
 * Java 8/Nashorn; all Swing changes happen on the EDT. Preview and status
 * snapshots cross threads through Java atomics. Radio/gate code is untouched.
 */
function CameraDashboard(simulation,warning,sendControl) {
  this.simulation=simulation;this.warning=warning;this.sendControl=sendControl;
  this.disabled=false;this.warned=false;this.frame=null;this.ui=null;this.observer=null;this.cooja=null;
  this.pending=null;this.previewPending=null;this.waitingPreview=null;
  this.queued=null;this.closed=null;this.Swing=null;this.Runnable=null;
  try {
    var Cooja=Java.type('org.contikios.cooja.Cooja');
    if(!Cooja.isVisualized()){this.disabled=true;return;}
    this.cooja=simulation.getCooja();
    var Reference=Java.type('java.util.concurrent.atomic.AtomicReference');
    var BooleanType=Java.type('java.util.concurrent.atomic.AtomicBoolean');
    this.pending=new Reference();this.previewPending=new Reference();
    this.queued=new BooleanType(false);this.closed=new BooleanType(false);
    this.Swing=Java.type('javax.swing.SwingUtilities');this.Runnable=Java.type('java.lang.Runnable');
  } catch(e){this.disabled=true;this.warn(e);}
}
CameraDashboard.prototype.warn=function(reason){
  if(this.warned)return;this.warned=true;
  try{if(typeof this.warning==='function')this.warning(String(reason));}catch(ignore){}
};
CameraDashboard.prototype.update=function(status){
  if(this.disabled||this.closed.get())return;
  try{
    this.pending.set(new java.lang.String(JSON.stringify({model:cameraDashboardModel(status),
      view:status.camera_view||null,fresh:status.camera_view_fresh===true,report_dir:status.report_dir||null})));
    this.schedule();
  }catch(e){this.warn(e);}
};
CameraDashboard.prototype.updatePreview=function(bytes,cameraSession,frame){
  if(this.disabled||this.closed.get()||!bytes)return;
  this.previewPending.set(Java.to([bytes,new java.lang.String(String(cameraSession)),java.lang.Long.valueOf(Number(frame))],'java.lang.Object[]'));
  this.schedule();
};
CameraDashboard.prototype.schedule=function(){
  if(this.closed.get()||!this.queued.compareAndSet(false,true))return;
  var self=this;
  this.Swing.invokeLater(new this.Runnable({run:function(){
    try{
      if(self.closed.get())return;
      var snapshot=self.pending.getAndSet(null),preview=self.previewPending.getAndSet(null);
      if(snapshot!==null||preview!==null){
        if(!self.frame)self.create();
        if(self.frame&&!self.closed.get()){
          if(snapshot!==null){var data=JSON.parse(String(snapshot));self.render(data.model,data.view,data.fresh,data.report_dir);}
          if(preview!==null)self.waitingPreview=preview;
          if(self.waitingPreview!==null&&self.renderPreview(self.waitingPreview))self.waitingPreview=null;
        }
      }
    }catch(e){self.warn(e);self.dispose();}
    finally{
      self.queued.set(false);
      if(!self.closed.get()&&(self.pending.get()!==null||self.previewPending.get()!==null))self.schedule();
    }
  }}));
};
CameraDashboard.prototype.create=function(){
  if(this.cooja.getSimulation()!==this.simulation){this.dispose();return;}
  var Frame=Java.type('javax.swing.JFrame'),Panel=Java.type('javax.swing.JPanel'),Label=Java.type('javax.swing.JLabel');
  var Progress=Java.type('javax.swing.JProgressBar');
  var Scroll=Java.type('javax.swing.JScrollPane'),Split=Java.type('javax.swing.JSplitPane');
  var Box=Java.type('javax.swing.BoxLayout'),Scrollable=Java.type('javax.swing.Scrollable');
  var Borders=Java.type('javax.swing.BorderFactory'),Border=Java.type('java.awt.BorderLayout'),Grid=Java.type('java.awt.GridLayout');
  var Dimension=Java.type('java.awt.Dimension'),Font=Java.type('java.awt.Font'),Color=Java.type('java.awt.Color');
  var Graphics=Java.type('java.awt.GraphicsEnvironment'),Toolkit=Java.type('java.awt.Toolkit'),Hints=Java.type('java.awt.RenderingHints');
  var Windows=Java.type('java.awt.Window'),Adapter=Java.type('java.awt.event.WindowAdapter'),Observer=Java.type('java.util.Observer');
  var Component=Java.type('javax.swing.JComponent'),Key=Java.type('javax.swing.KeyStroke');
  var Action=Java.extend(Java.type('javax.swing.AbstractAction')),System=Java.type('java.lang.System');
  var self=this,name='BTL_CAMERA_DASHBOARD',existing=Windows.getWindows();
  for(var old=0;old<existing.length;old++)if(String(existing[old].getName())===name)existing[old].dispose();
  var colors={bg:new Color(36,29,26),card:new Color(59,48,42),text:new Color(239,234,230),
    muted:new Color(172,162,154),good:new Color(130,219,102),warn:new Color(245,194,94),bad:new Color(244,119,111)};
  function panel(l,bg){var p=new Panel(l);p.setBackground(bg||colors.bg);return p;}
  function label(size,bold,tone){var l=new Label(' ');l.setForeground(colors[tone||'text']);l.setFont(new Font('Dialog',bold?Font.BOLD:Font.PLAIN,size));return l;}
  function row(left,right){var p=panel(new Border(8,0));p.add(left,Border.CENTER);if(right)p.add(right,Border.EAST);return p;}
  function line(p,size,bold,tone,height){var l=label(size,bold,tone);l.setAlignmentX(0);l.setMaximumSize(new Dimension(2147483647,height));p.add(l);return l;}
  var ui={colors:colors,Font:Font,cards:[],previewImage:null,previewFrame:-1,cameraSession:null,
    fresh:false,controlEnabled:false,drawBounds:null,reportDir:null,saving:false,saveNotice:''};this.ui=ui;
  var Preview=Java.extend(Panel,{
    paintComponent:function(g){
      var w=ui.preview.getWidth(),h=ui.preview.getHeight();g.setColor(new Color(10,10,10));g.fillRect(0,0,w,h);ui.drawBounds=null;
      var image=ui.previewImage;
      if(image){
        var scale=Math.min(w/image.getWidth(),h/image.getHeight());
        var dw=Math.max(1,Math.round(image.getWidth()*scale)),dh=Math.max(1,Math.round(image.getHeight()*scale));
        var x=Math.floor((w-dw)/2),y=Math.floor((h-dh)/2);
        g.setRenderingHint(Hints.KEY_INTERPOLATION,Hints.VALUE_INTERPOLATION_BILINEAR);g.drawImage(image,x,y,dw,dh,null);
        ui.drawBounds={x:x,y:y,width:dw,height:dh};
        if(!ui.fresh){g.setColor(new Color(0,0,0,155));g.fillRect(0,0,w,h);}
      }
      if(!image||!ui.fresh){g.setColor(colors.warn);g.setFont(new Font('Dialog',Font.BOLD,17));g.drawString(image?'CAMERA STOPPED / STALE IMAGE':'WAITING FOR CAMERA',20,32);}
    }
  });
  ui.preview=new Preview();ui.preview.setPreferredSize(new Dimension(960,540));ui.preview.setMinimumSize(new Dimension(100,120));
  var cameraArea=panel(new Border(0,4));cameraArea.setBorder(Borders.createEmptyBorder(5,8,0,8));cameraArea.add(ui.preview,Border.CENTER);
  ui.cameraInfo=label(11,false,'muted');cameraArea.add(ui.cameraInfo,Border.NORTH);
  ui.preview.setToolTipText('E: send/pause | A: all | 1-5: light | [ ]: step | Ctrl+S: save PNG | F11: maximize | Q/Esc: stop');
  var scroll=null,Board=Java.extend(Panel,Scrollable);
  var board=new Board(new Border(0,5),{
    getPreferredScrollableViewportSize:function(){return new Dimension(1040,335);},
    getScrollableTracksViewportWidth:function(){return scroll!==null&&scroll.getViewport().getWidth()>=760;},
    getScrollableTracksViewportHeight:function(){return scroll!==null&&scroll.getViewport().getHeight()>=335;},
    getScrollableUnitIncrement:function(){return 16;},getScrollableBlockIncrement:function(){return 64;}
  });board.setBackground(colors.bg);board.setBorder(Borders.createEmptyBorder(5,8,5,8));
  var header=panel(new Grid(4,1,0,1));header.setPreferredSize(new Dimension(1000,75));
  ui.title=label(18,true);ui.state=label(16,true,'good');header.add(row(ui.title,ui.state));
  ui.camera=label(15,true,'good');ui.source=label(11,false,'muted');header.add(row(ui.camera,ui.source));
  ui.edge=label(11,false,'muted');ui.root=label(11,false,'muted');header.add(row(ui.edge,ui.root));
  ui.last=label(13,true,'good');ui.total=label(12,true,'good');header.add(row(ui.last,ui.total));board.add(header,Border.NORTH);
  var cards=panel(new Grid(1,5,7,0));
  for(var i=0;i<5;i++){
    var p=panel(null,colors.card);p.setLayout(new Box(p,Box.Y_AXIS));
    p.setBorder(Borders.createCompoundBorder(Borders.createMatteBorder(3,0,0,0,colors.good),Borders.createEmptyBorder(4,6,4,6)));
    var c={panel:p};c.title=line(p,11,false,'text',17);c.on=line(p,21,true,'muted',25);c.level=line(p,11,false,'text',17);
    c.bar=new Progress(0,100);c.bar.setForeground(colors.good);c.bar.setBackground(new Color(89,77,69));c.bar.setBorderPainted(false);c.bar.setStringPainted(false);c.bar.setAlignmentX(0);c.bar.setMaximumSize(new Dimension(2147483647,4));p.add(c.bar);
    c.mode=line(p,11,false,'muted',17);c.ack=line(p,14,true,'good',19);c.network=line(p,10,false,'muted',17);
    c.input=line(p,11,false,'text',18);c.output=line(p,11,false,'text',18);c.elapsed=line(p,14,true,'good',23);
    c.input_sim=line(p,10,false,'muted',16);c.output_sim=line(p,10,false,'muted',16);ui.cards.push(c);cards.add(p);
  }
  board.add(cards,Border.CENTER);
  var footer=panel(new Grid(2,1,0,1));ui.summary=label(11,false);ui.rate=label(10,false,'muted');ui.clock_note=label(10,false,'muted');
  footer.add(row(ui.summary,ui.rate));footer.add(ui.clock_note);board.add(footer,Border.SOUTH);
  board.setPreferredSize(new Dimension(1040,335));
  scroll=new Scroll(board);scroll.setBorder(Borders.createEmptyBorder());scroll.getViewport().setBackground(colors.bg);scroll.setMinimumSize(new Dimension(200,100));
  // The board may scroll when the user gives more room to the camera. All
  // measurements remain accessible; the divider does not change any timing.
  ui.board=board;ui.boardScroll=scroll;
  var split=new Split(Split.VERTICAL_SPLIT,cameraArea,scroll);ui.split=split;
  split.setResizeWeight(.56);split.setContinuousLayout(true);split.setOneTouchExpandable(true);split.setDividerSize(8);
  split.setBorder(Borders.createEmptyBorder());
  var root=panel(new Border());root.add(split,Border.CENTER);ui.content=root;
  var frame=new Frame('BTL | Camera + 5 lights | Input / Output timing');this.frame=frame;
  frame.setName(name);frame.setDefaultCloseOperation(Frame.DISPOSE_ON_CLOSE);frame.setContentPane(root);frame.setMinimumSize(new Dimension(780,500));
  var config=Graphics.getLocalGraphicsEnvironment().getDefaultScreenDevice().getDefaultConfiguration();
  var bounds=config.getBounds(),insets=Toolkit.getDefaultToolkit().getScreenInsets(config);
  frame.setBounds(bounds.x+insets.left+6,bounds.y+insets.top+6,
    Math.max(780,bounds.width-insets.left-insets.right-12),Math.max(500,bounds.height-insets.top-insets.bottom-12));
  split.setDividerLocation(.56);
  var Listener=Java.extend(Adapter);frame.addWindowListener(new Listener({windowClosed:function(){self.dispose();}}));
  this.observer=new Observer({update:function(){if(self.cooja.getSimulation()!==self.simulation)self.close();}});this.cooja.addObserver(this.observer);
  var keys=['e','a','z','x','c','v','b','1','2','3','4','5','[',']','q'];
  for(i=0;i<keys.length;i++)(function(key){
    var id='camera-'+key;frame.getRootPane().getInputMap(Component.WHEN_IN_FOCUSED_WINDOW).put(Key.getKeyStroke('typed '+key),id);
    frame.getRootPane().getActionMap().put(id,new Action({actionPerformed:function(){self.control(key);}}));
  })(keys[i]);
  frame.getRootPane().getInputMap(Component.WHEN_IN_FOCUSED_WINDOW).put(Key.getKeyStroke('F11'),'maximize');
  frame.getRootPane().getActionMap().put('maximize',new Action({actionPerformed:function(){self.maximize();}}));
  frame.getRootPane().getInputMap(Component.WHEN_IN_FOCUSED_WINDOW).put(Key.getKeyStroke('ESCAPE'),'camera-q');
  frame.getRootPane().getInputMap(Component.WHEN_IN_FOCUSED_WINDOW).put(Key.getKeyStroke('control S'),'save-report');
  frame.getRootPane().getActionMap().put('save-report',new Action({actionPerformed:function(){self.saveReport();}}));
  if(String(System.getProperty('btl.dashboard.test_hidden','false'))==='true')frame.addNotify();else frame.setVisible(true);
  var selfSplit=split;
  this.Swing.invokeLater(new this.Runnable({run:function(){if(!self.closed.get())selfSplit.setDividerLocation(.56);}}));
};
CameraDashboard.prototype.control=function(action){
  if(!this.ui||!this.ui.controlEnabled||typeof this.sendControl!=='function')return;
  try{this.sendControl(action,this.ui.cameraSession);}catch(e){this.warn(e);}
};
CameraDashboard.prototype.maximize=function(){
  if(!this.frame)return;var Frame=Java.type('javax.swing.JFrame');
  this.frame.setExtendedState((this.frame.getExtendedState()&Frame.MAXIMIZED_BOTH)!==0?Frame.NORMAL:Frame.MAXIMIZED_BOTH);
};
CameraDashboard.prototype.render=function(model,view,fresh,reportDir){
  var ui=this.ui;ui.reportDir=reportDir?String(reportDir):null;
  var fields=['title','state','camera','edge','root','last','total','summary','rate','clock_note'];
  for(var k=0;k<fields.length;k++){ui[fields[k]].setText(String(model[fields[k]]||' '));ui[fields[k]].setToolTipText(String(model[fields[k]]||''));}
  ui.source.setText(String(model.source||''));ui.state.setForeground(ui.colors[model.state_tone]||ui.colors.muted);
  ui.cameraInfoText=String(model.camera_target||'Target: -- | Step: --')+' | '+String(model.camera_mode||'');
  var cameraInfo=ui.cameraInfoText+(ui.saveNotice?' | '+ui.saveNotice:'');
  ui.cameraInfo.setText(cameraInfo);ui.cameraInfo.setToolTipText(cameraInfo);
  var session=view?String(view.camera_session):null;
  if(ui.cameraSession!==session){ui.cameraSession=session;ui.previewFrame=-1;ui.previewImage=null;ui.preview.repaint();}
  ui.fresh=!!(fresh&&view&&view.alive!==false);ui.controlEnabled=ui.fresh&&view.ui!=='separate';
  if(view&&view.has_image===false){ui.previewImage=null;ui.preview.repaint();}
  for(var i=0;i<ui.cards.length;i++){
    var c=ui.cards[i],data=model.cards[i];c.title.setText(data.title);c.on.setText('\u25cf '+data.on_text);c.on.setForeground(data.on===true?ui.colors.good:ui.colors.muted);
    c.level.setText(data.level_text);c.bar.setValue(data.level===null?0:data.level);c.bar.setVisible(data.level!==null);
    c.mode.setText(data.mode+' | '+data.hop);c.ack.setText(data.ack);c.ack.setFont(new ui.Font('Dialog',ui.Font.BOLD,data.ack.length>12?10:14));c.ack.setForeground(ui.colors[data.ack_tone]||ui.colors.muted);
    c.network.setText(data.network);c.input.setText(data.input);c.output.setText(data.output);c.elapsed.setText(data.elapsed);
    c.input_sim.setText(data.input_sim);c.output_sim.setText(data.output_sim);c.elapsed.setToolTipText(data.elapsed);c.ack.setToolTipText(data.ack);c.network.setToolTipText(data.network);
  }
  ui.preview.repaint();
};
CameraDashboard.prototype.renderPreview=function(preview){
  var ui=this.ui;if(!ui)return false;
  if(String(preview[1])!==ui.cameraSession)return false;
  if(Number(preview[2])<=ui.previewFrame)return true;
  var Stream=Java.type('java.io.ByteArrayInputStream'),ImageIO=Java.type('javax.imageio.ImageIO');
  var stream=new Stream(preview[0]);
  try{
    var image=ImageIO.read(stream);
    if(image&&image.getWidth()<=1920&&image.getHeight()<=1440){ui.previewImage=image;ui.previewFrame=Number(preview[2]);ui.preview.repaint();}
    else{ui.previewImage=null;ui.preview.repaint();}
  }catch(e){ui.previewImage=null;ui.preview.repaint();this.warn('Camera preview unavailable: '+e);}
  finally{stream.close();}
  return true;
};
CameraDashboard.prototype.captureReportImage=function(){
  // Render a full report independently of the VM display resolution. Resize
  // only the content pane during this EDT call, then restore every view setting.
  // The native frame never moves/resizes, so the user sees no desktop flicker.
  var ui=this.ui,content=this.frame.getContentPane(),Image=Java.type('java.awt.image.BufferedImage');
  var oldSize=content.getSize(),oldDivider=ui.split.getDividerLocation();
  var oldPosition=ui.boardScroll.getViewport().getViewPosition();
  function layout(component){
    if(typeof component.doLayout==='function')component.doLayout();
    if(typeof component.getComponents==='function'){
      var children=component.getComponents();for(var i=0;i<children.length;i++)layout(children[i]);
    }
  }
  var width=Math.max(1280,oldSize.width),height=Math.max(960,oldSize.height),image;
  try{
    content.setSize(width,height);layout(content);ui.split.setDividerLocation(.57);layout(content);
    ui.boardScroll.getViewport().setViewPosition(new java.awt.Point(0,0));
    image=new Image(width,height,Image.TYPE_INT_RGB);
    var graphics=image.createGraphics();content.printAll(graphics);graphics.dispose();
  }finally{
    content.setSize(oldSize);layout(content);ui.split.setDividerLocation(oldDivider);layout(content);
    ui.boardScroll.getViewport().setViewPosition(oldPosition);content.repaint();
  }
  return image;
};
CameraDashboard.prototype.saveReport=function(){
  var self=this,ui=this.ui;if(!ui||!ui.reportDir||ui.saving)return;
  var Image=Java.type('java.awt.image.BufferedImage'),File=Java.type('java.io.File'),ImageIO=Java.type('javax.imageio.ImageIO');
  var Thread=Java.type('java.lang.Thread'),System=Java.type('java.lang.System');
  var image=this.captureReportImage();
  var file=new File(new File(ui.reportDir),'report-'+String(System.currentTimeMillis())+'.png');
  ui.saving=true;ui.saveNotice='Saving PNG...';ui.cameraInfo.setText(ui.cameraInfoText+' | '+ui.saveNotice);
  var writer=new Thread(new this.Runnable({run:function(){
    var error=null;
    try{file.getParentFile().mkdirs();if(!ImageIO.write(image,'png',file))throw new Error('PNG writer unavailable');}
    catch(e){error=String(e);}
    self.Swing.invokeLater(new self.Runnable({run:function(){
      ui.saving=false;if(self.closed.get())return;
      ui.saveNotice=error?'Save failed':'Saved PNG: '+String(file.getName());
      ui.cameraInfo.setText(ui.cameraInfoText+' | '+ui.saveNotice);
      ui.cameraInfo.setToolTipText(error||String(file.getAbsolutePath()));
      if(error)self.warn(error);else self.lastReportPath=String(file.getAbsolutePath());
    }}));
  }}));writer.setName('BTL-report-png');writer.start();
};
CameraDashboard.prototype.dispose=function(){
  if(this.closed)this.closed.set(true);if(this.pending)this.pending.set(null);if(this.previewPending)this.previewPending.set(null);this.waitingPreview=null;
  if(this.observer&&this.cooja){this.cooja.deleteObserver(this.observer);this.observer=null;}
  if(this.frame&&this.frame.isDisplayable())this.frame.dispose();
};
CameraDashboard.prototype.close=function(){
  if(this.disabled||!this.closed)return;this.closed.set(true);this.pending.set(null);this.previewPending.set(null);
  var self=this;this.Swing.invokeLater(new this.Runnable({run:function(){self.dispose();}}));
};
