// Peau, yeux et cheveux : comment ils prennent la lumière. Chaque sommet porte son type dans « rough » :
//   .55–.57 peau (.558 : visage fin, sa brillance est dans le bleu de l'image de relief), .08 œil, .93 cheveux longs.
/** Complète le programme de dessin d'un personnage. s : programme de three.js, déjà muni de la variable vR. */
export function ombre(s, T) {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nvO=objectNormal;');
  const P = T.ShaderChunk.lights_physical_pars_fragment
    .replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );\n\tvec3 irradiance = dotNL * directLight.color;', `float dL = dot( geometryNormal, directLight.direction ), dotNL = saturate( dL );
	vec3 irradiance = dotNL * directLight.color, irrD = irradiance;
	if ( gPeau > .5 ) { const vec3 w = vec3( .34, .13, .07 ); irrD = saturate( ( dL + w ) / ( ( 1. + w ) * ( 1. + w ) ) ) * directLight.color; }
	else if ( gPoil > .5 ) { vec3 h = normalize( directLight.direction + geometryViewDir ); float a = dot( gT, h ), b = dot( normalize( gT + geometryNormal * .16 ), h ), k = saturate( dL * .7 + .3 ); irrD = k * directLight.color * .8;
		reflectedLight.directSpecular += directLight.color * k * ( ( gl_FrontFacing ? vec3( .010 ) + material.diffuseColor * .55 : vec3( 0. ) ) * pow( max( 0., 1. - a * a ), 70. ) + ( gl_FrontFacing ? .22 : 0. ) * material.diffuseColor * pow( max( 0., 1. - b * b ), 18. ) ); irradiance *= .12; }`)
    .replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert', 'reflectedLight.directDiffuse += irrD * BRDF_Lambert');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO; float gPeau=0., gPoil=0., gBr=-1.; vec3 gT=vec3(0.,1.,0.);')
    .replace('#include <lights_physical_pars_fragment>', P)
    // relief : pour un visage fin, le bleu donne la brillance et la hauteur du relief se recalcule
    .replace('#include <normal_fragment_maps>', T.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;', 'if(vR>.5565&&vR<.5595){ gBr=mapN.z*.5+.5; mapN.z=sqrt(max(.05,1.-dot(mapN.xy,mapN.xy))); } if(vR>.92&&vR<.94) gT=normalize(tbn[1]);\nmapN.xy *= normalScale;'))
    .replace('#include <lights_physical_fragment>', `gPeau=step(.55,vR)*step(vR,.57); gPoil=step(.92,vR)*step(vR,.94); if(gBr>=0.) roughnessFactor=clamp(gBr,.2,.9);
if(gPoil>.5&&!gl_FrontFacing) diffuseColor.rgb*=.3;
if(vR<.09){ float o=mix(.34,1.,smoothstep(.40,.06,vO.y))*mix(.62,1.,smoothstep(1.,.72,abs(vO.x)))*mix(.8,1.,smoothstep(-.5,-.2,vO.y)); diffuseColor.rgb*=o; }
#include <lights_physical_fragment>
if(gPeau>.5){ material.specularColor=vec3(.030); material.specularF90=.38; }`)
    // reflet de la fenêtre du ciel dans l'œil : c'est lui qui rend le regard vivant
    .replace('#include <opaque_fragment>', `if(vR<.09){ vec3 r=reflect(-normalize(vViewPosition),normalize(vNormal)); float c=smoothstep(.978,.990,dot(r,normalize(vec3(-.34,.46,.82))))+.35*smoothstep(.990,.996,dot(r,normalize(vec3(.30,-.10,.94)))); outgoingLight+=c*min(1.4,.10+.5*length(irradiance))*vec3(1.,.98,.95); }
#include <opaque_fragment>`);
  return s;
}
