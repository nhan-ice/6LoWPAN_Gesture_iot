/* Observation-only camera preview/control mailbox. No Cooja or webcam needed. */
var assert=require('assert'),fs=require('fs'),path=require('path'),vm=require('vm');
var source=fs.readFileSync(path.join(__dirname,'../tools/camera_view.js'),'utf8');
var files={},moves=[],warnings=[];
function File(directory,name) {this.path=name===undefined ? String(directory) : String(directory)+'/'+name;}
File.prototype.toString=function(){return this.path;};
File.prototype.toPath=function(){return this.path;};
File.prototype.isFile=function(){return this.path in files;};
File.prototype.length=function(){return this.path in files ? files[this.path].length : 0;};
function JString(value) {this.value=Buffer.isBuffer(value) ? value.toString('utf8') : String(value);}
JString.prototype.toString=function(){return this.value;};
JString.prototype.getBytes=function(){return Buffer.from(this.value,'utf8');};
var Files={readAllBytes:function(name){if(!(name in files))throw Error('No file');return files[name];},
  write:function(name,value){files[name]=Buffer.from(value);},
  move:function(from,to,options){assert(options.indexOf('REPLACE_EXISTING')>=0);assert(options.indexOf('ATOMIC_MOVE')>=0);
    moves.push([from,to]);files[to]=files[from];delete files[from];}};
var types={'java.io.File':File,'java.nio.file.Files':Files,'java.lang.String':JString,
  'java.nio.file.StandardCopyOption':{REPLACE_EXISTING:'REPLACE_EXISTING',ATOMIC_MOVE:'ATOMIC_MOVE'}};
var context={Java:{type:function(name){assert(name in types);return types[name];},to:function(items){return Array.from(items);}}};
vm.createContext(context);vm.runInContext(source,context);
function write(value,image) {
  files['/runtime/camera_view.json']=Buffer.from(JSON.stringify(value),'utf8');
  if(image!==undefined) files['/runtime/camera_view.jpg']=Buffer.from(image);
}
function sample(values) {
  var value={session:'cooja',camera_session:'camera-a',timestamp_ms:1000,frame:1,alive:true,enabled:false,
    present:1,right:7,left:0,count_a:3,count_b:0,total:3,ai_ms:465,mode:'PREVIEW - E to enable',target:0,step:20,control_revision:-1};
  Object.keys(values||{}).forEach(function(name){value[name]=values[name];});return value;
}
function plain(value){return JSON.parse(JSON.stringify(value));}
var box=new context.CameraViewMailbox(new File('/runtime'),'cooja',function(message){warnings.push(message);});
var result=box.poll(1000);assert.strictEqual(result.view,null);assert.strictEqual(result.fresh,false);assert.strictEqual(result.image,null);
assert(!box.control('e',1000),'No camera must reject UI input');
write(sample(),[255,216,4,255,217]);
result=box.poll(1000);assert(result.fresh);assert.strictEqual(result.view.enabled,false);
assert.strictEqual(result.view.total,3);assert(result.image,'Disabled camera still shows preview');
assert.strictEqual(box.poll(1001).image,null,'Same image is not repeatedly decoded');
assert(box.control('e',1001));
var command=JSON.parse(String(files['/runtime/camera_control.json']));
assert.deepStrictEqual(command,{session:'cooja',camera_session:'camera-a',revision:1,timestamp_ms:1001,action:'e'});
assert.strictEqual(moves.length,1);assert(!('/runtime/camera_control.tmp' in files));
assert(!box.control('3',1002),'A quick second click must wait for worker acknowledgement');
assert.strictEqual(JSON.parse(String(files['/runtime/camera_control.json'])).action,'e');
write(sample({control_revision:1}));box.poll(1002);
assert(box.control('3',1002));assert.strictEqual(JSON.parse(String(files['/runtime/camera_control.json'])).revision,2);
['execute','E','e\nq','',true,null].forEach(function(action){assert(!box.control(action,1002));});
result.view.enabled=true;assert.strictEqual(box.view.enabled,false,'Returned metadata must not mutate accepted preview state');

// Invalid files leave the last accepted observation available but cannot update
// its timestamp, revive stale data, or inject a fake camera count.
var malformed=[sample({session:'other'}),sample({camera_session:'../camera'}),sample({enabled:1}),
  sample({alive:1}),sample({frame:-1}),sample({right:32}),sample({present:true}),
  sample({count_a:6}),sample({ai_ms:-1}),sample({total:11}),sample({target:8}),sample({step:0})];
malformed.forEach(function(value){write(value);var read=box.poll(1005);assert.strictEqual(read.view.camera_session,'camera-a');
  assert.strictEqual(read.view.timestamp_ms,1000);assert.strictEqual(read.view.total,3);});
files['/runtime/camera_view.json']=Buffer.from('{');assert.strictEqual(box.poll(1005).view.total,3);
files['/runtime/camera_view.json']=Buffer.alloc(5000,32);assert.strictEqual(box.poll(1005).view.total,3);
result=box.poll(3001);assert.strictEqual(result.fresh,false);assert.strictEqual(result.view.fresh,false);
assert.strictEqual(result.image,null);assert(!box.control('q',3001),'Stale camera cannot receive controls');

// A worker restart has a distinct camera session and may start again at frame0.
write(sample({camera_session:'camera-b',frame:0,timestamp_ms:3100,present:null,right:null,left:null,
  count_a:null,count_b:null,total:null,ai_ms:null,mode:'UNCERTAIN\nHAND'}),[255,216,8,255,217]);
result=box.poll(3100);assert(result.fresh && result.image);assert.strictEqual(result.view.total,null);
assert.strictEqual(result.view.mode,'UNCERTAIN HAND');assert(box.control('e',3100));
command=JSON.parse(String(files['/runtime/camera_control.json']));assert.strictEqual(command.camera_session,'camera-b');
assert.strictEqual(command.revision,3);
write(sample({camera_session:'camera-b',frame:0,timestamp_ms:3099,enabled:true}));
assert.strictEqual(box.poll(3101).view.timestamp_ms,3100,'Older heartbeat cannot replace current metadata');
write(sample({camera_session:'camera-b',frame:2,timestamp_ms:3102,alive:false}));
result=box.poll(3102);assert(!result.fresh);assert.strictEqual(result.view.alive,false);assert(!box.control('e',3102));
write(sample({camera_session:'camera-b',frame:1,timestamp_ms:3101,alive:true}));
assert.strictEqual(box.poll(3103).view.alive,false,'Old frame cannot revive a closed camera');

// Bad images never reach the renderer and may be retried when a complete JPEG
// replaces the interrupted file. Metadata may still report a running worker.
write(sample({camera_session:'camera-b',frame:3,timestamp_ms:3200}),[255,216,8]);
assert.strictEqual(box.poll(3200).image,null);
files['/runtime/camera_view.jpg']=Buffer.from([255,216,9,255,217]);assert(box.poll(3201).image);
var overLimit=Buffer.alloc(524289,255);overLimit[1]=216;overLimit[overLimit.length-1]=217;
write(sample({camera_session:'camera-b',frame:4,timestamp_ms:3202}),overLimit);
assert.strictEqual(box.poll(3202).image,null);
var reportJpeg=Buffer.alloc(350000,255);reportJpeg[1]=216;reportJpeg[reportJpeg.length-1]=217;
write(sample({camera_session:'camera-b',frame:4,timestamp_ms:3202}),reportJpeg);
assert.strictEqual(box.poll(3202).image.length,350000,'Report preview must retain larger native camera JPEG');
write(sample({camera_session:'camera-b',frame:5,timestamp_ms:3203,has_image:false}),[255,216,9,255,217]);
result=box.poll(3203);assert.strictEqual(result.image,null);assert.strictEqual(result.view.has_image,false);
write(sample({camera_session:'camera-b',frame:6,timestamp_ms:3500}),[255,216,9,255,217]);
assert.strictEqual(box.poll(3200).fresh,false,'Excessively future timestamps are not fresh');

// Two Cooja sessions cannot share an old preview or control stream.
var other=new context.CameraViewMailbox(new File('/runtime'),'other');
assert.strictEqual(other.poll(3500).view,null);assert(!other.control('e',3500));
// A mailbox reloaded for the same worker starts above its acknowledged revision.
write(sample({camera_session:'camera-c',frame:1,timestamp_ms:4000,control_revision:20}));
var reload=new context.CameraViewMailbox(new File('/runtime'),'cooja');reload.poll(4000);
assert(reload.control('e',4001));assert.strictEqual(JSON.parse(String(files['/runtime/camera_control.json'])).revision,21);
// Expired clicks are not resent; a later action can proceed once the caller
// chooses it, and the old toggle action does not appear in a second write.
write(sample({camera_session:'camera-c',frame:2,timestamp_ms:6002,control_revision:20}));reload.poll(6002);
assert(reload.control('a',6002));assert.strictEqual(JSON.parse(String(files['/runtime/camera_control.json'])).action,'a');
assert.strictEqual(warnings.length,0);
console.log('CAMERA_VIEW_PASS: preview-only metadata/JPEG, disabled/unknown/stale states, session isolation, ordered frames and atomic controls');
