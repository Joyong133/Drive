@tool
extends EditorPlugin
var p: EditorExportPlugin
class QuestExport extends EditorExportPlugin:
	func _get_name(): return "QuestExport"
	func _supports_platform(pl): return pl is EditorExportPlatformAndroid
	func _get_android_manifest_activity_element_contents(_pl, _d):
		return """
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="com.oculus.intent.category.VR" />
                <category android:name="org.khronos.openxr.intent.category.IMMERSIVE_HMD" />
            </intent-filter>
"""
func _enter_tree(): p = QuestExport.new(); add_export_plugin(p)
func _exit_tree(): remove_export_plugin(p); p = null
