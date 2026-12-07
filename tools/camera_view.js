/* Camera preview and UI controls only. Nothing in this mailbox injects a
 * finger frame, changes a gate, or substitutes for an observed network event.
 * ES5 for the Java 8/Nashorn used by classic Cooja.
 */
function CameraViewMailbox(directory,session,warning) {
  this.directory=directory;this.session=String(session);this.warning=warning;
  this.view=null;this.revision=0;this.imageKey=null;this.warned=false;
  this.pendingRevision=null;this.pendingCamera=null;this.pendingUntil=0;
  this.File=Java.type('java.io.File');this.Files=Java.type('java.nio.file.Files');
  this.String=Java.type('java.lang.String');
  this.Standard=Java.type('java.nio.file.StandardCopyOption');
  this.metadataFile=new this.File(directory,'camera_view.json');
  this.imageFile=new this.File(directory,'camera_view.jpg');
  this.controlFile=new this.File(directory,'camera_control.json');
}
CameraViewMailbox.prototype.integer=function(value,min,max) {
  return typeof value==='number' && isFinite(value) && Math.floor(value)===value && value>=min && value<=max;
};
CameraViewMailbox.prototype.warn=function(reason) {
  if(this.warned) return;this.warned=true;
  try {if(typeof this.warning==='function') this.warning(String(reason));} catch(ignore) {}
};
CameraViewMailbox.prototype.valid=function(value) {
  var integer=this.integer;
  if(!value || typeof value!=='object' || Array.isArray(value) ||
     value.session!==this.session || typeof value.camera_session!=='string' ||
     !/^[A-Za-z0-9_-]{1,96}$/.test(value.camera_session) ||
     !integer(value.timestamp_ms,0,9007199254740991) || !integer(value.frame,0,9007199254740991) ||
     typeof value.alive!=='boolean' || typeof value.enabled!=='boolean') return false;
  if(value.has_image!==undefined && typeof value.has_image!=='boolean') return false;
  if(value.ui!==undefined && value.ui!=='cooja' && value.ui!=='separate') return false;
  if(value.control_revision!==undefined && !integer(value.control_revision,-1,9007199254740991)) return false;
  var fields={present:[0,1],right:[0,31],left:[0,31],count_a:[0,5],count_b:[0,5],total:[0,10],ai_ms:[0,60000]};
  for(var name in fields) {
    if(Object.prototype.hasOwnProperty.call(fields,name) && value[name]!==null && value[name]!==undefined &&
       !integer(value[name],fields[name][0],fields[name][1])) return false;
  }
  if(value.target!==undefined && value.target!==null && value.target!==0 && !integer(value.target,3,7)) return false;
  if(value.step!==undefined && value.step!==null && !integer(value.step,1,100)) return false;
  if(value.mode!==undefined && value.mode!==null && (typeof value.mode!=='string' || value.mode.length>160)) return false;
  return true;
};
CameraViewMailbox.prototype.sanitize=function(value) {
  var result={session:this.session,camera_session:value.camera_session,timestamp_ms:value.timestamp_ms,
    frame:value.frame,alive:value.alive,enabled:value.enabled,has_image:value.has_image!==false,
    control_revision:value.control_revision===undefined ? -1 : value.control_revision,
    ui:value.ui===undefined ? 'cooja' : value.ui};
  var fields=['present','right','left','count_a','count_b','total','ai_ms','target','step'];
  for(var i=0;i<fields.length;i++) result[fields[i]]=value[fields[i]]===undefined ? null : value[fields[i]];
  result.mode=typeof value.mode==='string' ? value.mode.replace(/[\r\n]/g,' ') : '';
  return result;
};
CameraViewMailbox.prototype.isFresh=function(view,nowMs) {
  if(!view || !view.alive) return false;
  var age=nowMs-view.timestamp_ms;
  return age>=-200 && age<=2000;
};
CameraViewMailbox.prototype.poll=function(nowMs) {
  var image=null;
  try {
    if(this.metadataFile.isFile() && this.metadataFile.length()>0 && this.metadataFile.length()<4096) {
      var raw=JSON.parse(String(new this.String(this.Files.readAllBytes(this.metadataFile.toPath()),'UTF-8')));
      if(this.valid(raw)) {
        var previous=this.view;
        // Regressing observations cannot revive a stopped worker or replace a
        // later camera frame. A new worker has a distinct camera_session.
        if(!previous || raw.camera_session!==previous.camera_session ||
           (raw.frame>=previous.frame && raw.timestamp_ms>=previous.timestamp_ms)) {
          this.view=this.sanitize(raw);
          this.revision=Math.max(this.revision,this.view.control_revision);
          if(this.pendingCamera!==this.view.camera_session || this.view.control_revision>=this.pendingRevision) {
            this.pendingRevision=null;this.pendingCamera=null;
          }
        }
      }
    }
    var fresh=this.isFresh(this.view,nowMs),key=this.view ? this.view.camera_session+':'+this.view.frame : null;
    if(fresh && this.view.has_image && key!==this.imageKey && this.imageFile.isFile() &&
       this.imageFile.length()>=4 && this.imageFile.length()<=524288) {
      var bytes=this.Files.readAllBytes(this.imageFile.toPath());
      if(bytes.length>=4 && bytes.length<=524288 && (bytes[0]&255)===255 && (bytes[1]&255)===216 &&
         (bytes[bytes.length-2]&255)===255 && (bytes[bytes.length-1]&255)===217) {
        image=bytes;this.imageKey=key;
      }
    }
  } catch(ignore) { /* An interrupted write or invalid preview is not input. */ }
  var resultView=this.view ? this.sanitize(this.view) : null;
  var resultFresh=this.isFresh(this.view,nowMs);
  if(resultView) resultView.fresh=resultFresh;
  return {view:resultView,fresh:resultFresh,image:image};
};
CameraViewMailbox.prototype.control=function(action,nowMs) {
  if(typeof action!=='string' || !/^(e|a|z|x|c|v|b|\[|\]|q|1|2|3|4|5)$/.test(action) ||
     !this.isFresh(this.view,nowMs)) return false;
  // The worker may take hundreds of milliseconds between reads. Wait for its
  // acknowledgement instead of overwriting an unread Enable/Pause click.
  if(this.pendingRevision!==null && this.pendingCamera===this.view.camera_session && nowMs<=this.pendingUntil) return false;
  // Expiration abandons the previous click. Never replay a toggle automatically.
  this.pendingRevision=null;this.pendingCamera=null;
  var next=this.revision+1;
  var data={session:this.session,camera_session:this.view.camera_session,revision:next,
    timestamp_ms:nowMs,action:action};
  try {
    var temporary=new this.File(this.directory,'camera_control.tmp');
    this.Files.write(temporary.toPath(),new this.String(JSON.stringify(data)).getBytes('UTF-8'));
    this.Files.move(temporary.toPath(),this.controlFile.toPath(),
      Java.to([this.Standard.REPLACE_EXISTING,this.Standard.ATOMIC_MOVE],'java.nio.file.CopyOption[]'));
    this.revision=next;this.pendingRevision=next;this.pendingCamera=this.view.camera_session;
    this.pendingUntil=nowMs+2000;return true;
  } catch(e) {this.warn(e);return false;}
};
