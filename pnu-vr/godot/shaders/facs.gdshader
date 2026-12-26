shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// LOD0 외벽 칸 인스턴스 / STATIC: 옥상·난간·기단
#include "common.gdshaderinc"
#include "fac_core.gdshaderinc"
#define STATIC
#include "fac0_body.gdshaderinc"
