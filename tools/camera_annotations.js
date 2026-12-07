/* Optional Cooja diagram labels. This never sends data to simulated motes.
 * Contiki 3.0 MoteAttributes has no public setter; its private handleNewLog
 * accepts "#A key=value", updates attributes and notifies the visualizer.
 * Verified API and syntax:
 * https://github.com/contiki-os/contiki/blob/3.0/tools/cooja/java/org/contikios/cooja/interfaces/MoteAttributes.java
 * https://github.com/contiki-os/contiki/blob/3.0/tools/cooja/java/org/contikios/cooja/plugins/skins/AttributeVisualizerSkin.java
 * Keep ES5 syntax for the Java 8 Nashorn used by classic Cooja.
 */
function CameraAnnotations(simulation, warning) {
  this.simulation=simulation;
  this.warning=warning;
  this.disabled=false;
  this.warned=false;
  this.attributeClass=null;
  this.logMethod=null;
  this.StringClass=null;
  this.lastValues={};
}
CameraAnnotations.prototype.warn=function(reason) {
  if(this.warned) return;
  this.warned=true;
  try {
    if(typeof this.warning==='function')
      this.warning('Camera diagram annotations unavailable: '+String(reason));
  } catch(ignore) { /* Display diagnostics must not interrupt measurement. */ }
};
CameraAnnotations.prototype.initialize=function() {
  if(this.logMethod) return true;
  if(this.disabled) return false;
  try {
    var Attributes=Java.type('org.contikios.cooja.interfaces.MoteAttributes');
    this.StringClass=Java.type('java.lang.String');
    this.attributeClass=Attributes.class;
    var signature=Java.to([this.StringClass.class],'java.lang.Class[]');
    try {
      // Also accept a Cooja build that exposes the same handler publicly.
      this.logMethod=this.attributeClass.getMethod('handleNewLog',signature);
    } catch(noPublicHandler) {
      this.logMethod=this.attributeClass.getDeclaredMethod('handleNewLog',signature);
      this.logMethod.setAccessible(true);
    }
    return true;
  } catch(e) {
    this.disabled=true;this.warn(e);return false;
  }
};
CameraAnnotations.prototype.set=function(nodeId,key,value) {
  if(this.disabled) return false;
  try {
    // Avoid attribute separators; a null value removes this label.
    key=String(key);
    if(!key || /[,=;\r\n]/.test(key)) return false;
    var line='#A '+key;
    if(value!==null && value!==undefined)
      line+='='+String(value).replace(/[,=;\r\n]/g,' ');
    var cacheKey=String(nodeId)+':'+key;
    if(this.lastValues[cacheKey]===line) return true;
    if(!this.initialize()) return false;
    var mote=this.simulation.getMoteWithID(Number(nodeId));
    if(!mote) {this.warn('mote '+nodeId+' not found');return false;}
    var attributes=mote.getInterfaces().getInterfaceOfType(this.attributeClass);
    if(!attributes) {this.warn('MoteAttributes missing on mote '+nodeId);return false;}
    this.logMethod.invoke(attributes,Java.to([new this.StringClass(line)],'java.lang.Object[]'));
    this.lastValues[cacheKey]=line;
    return true;
  } catch(e) {
    this.disabled=true;this.warn(e);return false;
  }
};
