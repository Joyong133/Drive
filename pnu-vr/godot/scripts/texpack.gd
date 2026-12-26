extends Resource
## 텍스처 배열을 이미지 묶음으로 저장(헤드리스 빌드에서는 GPU 에서 되읽을 수 없어서). 실행 시 조립한다.
@export var images: Array[Image] = []
func make() -> Texture2DArray:
	var t := Texture2DArray.new(); t.create_from_images(images); images = []; return t
static func tex(n: String) -> Texture:
	var r = load("res://gen/tex/%s.res" % n); return r.make() if r is Resource and r.has_method("make") else r
