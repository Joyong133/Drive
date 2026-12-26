shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, skip_vertex_transform;
#define CORR
instance uniform float g_row = 0.0;
instance uniform float g_sky = 1.0;
#include "int_core.gdshaderinc"
#include "int_body.gdshaderinc"
