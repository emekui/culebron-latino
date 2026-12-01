# EP01 · Prompts

- Formato de los prompts: genérico (inglés natural, un plano por generación). Producción por defecto en `serie.md`: `seedance`; cada bloque dice su proveedor con `- Proveedor:`, que manda sobre `serie.md`.
- Audio: sale del modelo. Diálogos en español, textuales, con acento del sur de Chile; música en edición.
- Idioma de los prompts: inglés; frases de continuidad copiadas sin cambios de `diseno-visual.md`.
- Proveedor por plano: BytePlus rechaza como imagen de entrada las caras fotorrealistas, así que los planos con cara van por `kling-api` y los planos sin cara (zorro, manos, objetos) van por `seedance`: P01-01, P01-03, P01-04, P01-06, P01-07, P01-08, P01-13, P01-18, P01-23, P01-24, P01-30, P01-33.
- Seedance cobra mínimo 3 s por video: los planos de 1,5 a 2,5 s se generan de 3 s y se recortan en edición. Kling cobra 5 s como mínimo.
- Nada se genera sin `produccion.py plan` y la frase `CONFIRMO <hash>` del autor.

## Fichas de referencia (antes de los planos)

Cada cara se genera una vez, se elige y se guarda en `referencias-visuales/` (por ejemplo `cara-de-elias.png`). Desde ahí, todo plano con esa cara usa la imagen como referencia.

### Elías Cárcamo
```text
Full-body character sheet of a 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, 1.78 m tall, front view with a head-and-shoulders profile inset on the same ground line. Small white scar across the knuckles of his left hand. Wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots. Calm, closed expression. Soft even key light from upper front-left, plain light-grey background, same face and hair in both views, no view labels, no callout lines, no props in hands, no text, no logos, no watermark.
```

### Niño Cárcamo
```text
Full-body character sheet of a 10-year-old Chilean boy, thin build, long narrow face, deep-set brown eyes, thick wavy black hair falling over his forehead, olive skin, front view with a head-and-shoulders profile inset on the same ground line. Wearing an oversized hand-knitted red wool sweater, dark corduroy trousers, small black rubber boots. Curious, serious expression. Soft even key light from upper front-left, plain light-grey background, no view labels, no callout lines, no props in hands, no text, no logos, no watermark.
```

### Fermín Mansilla
```text
Full-body character sheet of an elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, 1.60 m tall, front view with a head-and-shoulders profile inset on the same ground line. Wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots. Quiet, patient expression. Soft even key light from upper front-left, plain light-grey background, same face in both views, no view labels, no callout lines, no text, no logos, no watermark.
```

### Zorro del arrayanal
```text
Reference photo of a small dark grey Chiloé fox with rust-brown legs, short muzzle, thick dusky fur, round amber-yellow eyes, standing in profile and then facing the camera, on a plain light-grey background. Soft even light, natural fur texture, no collar, no text, no watermark.
```

### Rodrigo Barría
```text
Full-body character sheet of a 37-year-old Chilean man, tall and broad-shouldered, square clean-shaven jaw, light tanned skin, short neat chestnut hair with a side part, thin straight eyebrows, 1.84 m tall, front view with a head-and-shoulders profile inset on the same ground line. Wearing a clean unbranded navy-blue rain jacket, white collared shirt, dark jeans, polished brown leather boots. Confident half-smile. Soft even key light from upper front-left, plain light-grey background, no view labels, no callout lines, no props in hands, no text, no logos, no watermark.
```

### Aurora Mansilla
```text
Full-body character sheet of a 31-year-old Chilean woman, heart-shaped face, strong dark arched eyebrows, large dark brown eyes, long straight black hair in a thick braid over her right shoulder, warm brown skin, freckles across her nose, 1.65 m tall, with a small gap between her front teeth, front view with a head-and-shoulders profile inset on the same ground line. Wearing a mustard-yellow knitted wool cardigan over a black turtleneck, dark wide-leg trousers, short black rubber boots. Guarded, sharp expression. Soft even key light from upper front-left, plain light-grey background, same face and braid in both views, no view labels, no callout lines, no props in hands, no text, no logos, no watermark.
```

### Lugares y objetos
```text
Empty misty grove of old arrayán trees with smooth cinnamon-orange bark and twisted multi-stemmed trunks, knee-high ferns, dark mud with exposed roots, seen at eye level from the edge of a small clearing. Cold diffuse dusk light from the left between the trunks, low mist, vertical 9:16, empty, no people, no animals, no text, no watermark.
```
```text
Empty interior of a wooden boat-building shed on a beach with a corrugated zinc roof, half-built wooden fishing boat on blocks with its bow toward a wide open door, long workbench along the side wall under a single hanging bulb, seen from beside the workbench looking toward the open door and a grey beach of mud and pebbles. Cold grey daylight through the door, vertical 9:16, empty, no people, no signage, no logos, no watermark.
```
```text
Product-style reference of a small fixed-blade knife with a green painted wooden handle and a V-shaped notch carved near the end of the handle, shown twice side by side on a plain off-white surface: one new with a bright clean blade, one rusted with dried mud on the handle. Soft diffuse light, no text, no watermark.
```
```text
Product-style reference of a plain hand-carved wooden ring of bright orange arrayán wood, smooth and slightly uneven, about the size of a fingertip, on a plain off-white surface. Soft diffuse light, visible wood grain, no text, no watermark.
```

## P01-01 · El zorro en el lazo
- Modo: imagen a video (referencias: cuadro inicial P01-01)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical close-up at ground level, three-quarter angle. In a misty grove of old arrayán trees with smooth cinnamon-orange bark and twisted multi-stemmed trunks, knee-high ferns, dark mud with exposed roots, a small dark grey Chiloé fox with rust-brown legs, short muzzle, thick dusky fur, round amber-yellow eyes stands among the roots, its hind leg caught in a thin rusty wire snare tied to a root with a faded red cloth strip. Body pulled toward frame right, head turned toward frame left, ears back. Cold diffuse dusk light from frame left between the trunks, mist in the background. No blood, no wounds. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2.5-second shot at ground level. Starting from the fox standing with its hind leg caught in the wire snare. It pulls twice toward frame right; the wire stretches taut to the root. It stops, tense, looking toward frame left, and holds still until the end. A short fox yelp, the wire creaking. No blood, no injury. No subtitles, no background music.
```

## P01-02 · El niño se arrodilla
- Modo: imagen a video (referencias: cuadro inicial P01-02, cara del niño)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical medium shot at a child's eye level, frontal. In a misty grove of old arrayán trees with smooth cinnamon-orange bark and twisted multi-stemmed trunks, knee-high ferns, dark mud with exposed roots, a 10-year-old Chilean boy, thin build, long narrow face, deep-set brown eyes, thick wavy black hair falling over his forehead, olive skin, wearing an oversized hand-knitted red wool sweater, dark corduroy trousers, small black rubber boots, stands at the left edge of frame, hands empty at his sides, looking down toward frame right at something on the ground. Cold diffuse dusk light from frame left, half his face in soft shadow, mist behind. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static medium shot, one continuous 2.5-second shot. Starting from the boy standing at the left edge of frame. He steps forward, kneels in the mud and pulls a small green-handled knife from his trouser pocket. He holds still, kneeling, knife in his right hand, looking down toward frame right. Footsteps in mud, the fox panting off screen. The boy is calm and safe, no danger. No subtitles, no background music.
```

## P01-03 · El alambre cortado
- Modo: imagen a video (referencias: cuadro inicial P01-03)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot from slightly above. A child's hand in the cuff of an oversized hand-knitted red wool sweater, dark corduroy trousers, small black rubber boots holds a small fixed-blade knife with a green painted wooden handle and a V-shaped notch carved near the end of the handle, the blade resting against a thin rusty wire snare tied to a root with a faded red cloth strip. The rust-brown hind leg of a small fox is caught in the loop. Dark mud and orange arrayán roots fill the frame. Cold light from frame left. No blood. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 2.5-second shot. The child's hand cuts the wire with one firm pull of the knife; the notch on the green handle stays visible. The loop falls open and the fox's leg slips free and exits frame right. The hand stops, still holding the knife. A sharp snap of wire. No subtitles, no background music.
```

## P01-04 · El zorro no huye
- Modo: imagen a video (referencias: cuadro inicial P01-04)
- Duración: 3 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical close-up at ground level, frontal. In a misty grove of old arrayán trees with smooth cinnamon-orange bark and twisted multi-stemmed trunks, knee-high ferns, dark mud with exposed roots, a small dark grey Chiloé fox with rust-brown legs, short muzzle, thick dusky fur, round amber-yellow eyes stands free among the roots, facing the camera, mouth closed. The cut wire snare lies in the mud in front of it. Cold diffuse dusk light from frame left, a small glint in its eyes, mist behind. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
One continuous 3-second shot. Slow push-in from close-up to the fox's eyes. The fox does not move; it stares straight into the lens with round amber-yellow eyes, mouth closed, and holds completely still until the end. An old man's voice-over is heard in Spanish with a soft southern Chilean accent from Chiloé, deep and slow: "Te debo, Elías Cárcamo." The fox's mouth stays closed. No subtitles, no background music.
```

## P01-05 · El susto
- Modo: imagen a video (referencias: cuadro inicial P01-05, cara del niño)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. A 10-year-old Chilean boy, thin build, long narrow face, deep-set brown eyes, thick wavy black hair falling over his forehead, olive skin, wearing an oversized hand-knitted red wool sweater, dark corduroy trousers, small black rubber boots, kneels in the mud of a misty arrayán grove, eyes on something in front of him, lips closed. Cold diffuse light from frame left, mist behind. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2.5-second shot. Starting from the boy kneeling, still. His eyes widen and he rocks back onto his heels, ending seated in the mud, lips closed, staring ahead, and holds. An old man's voice-over is heard in Spanish with a soft southern Chilean accent from Chiloé: "Para siempre." The boy's lips stay closed. No subtitles, no background music.
```

## P01-06 · El cuchillo entre las raíces
- Modo: imagen a video (referencias: cuadro inicial P01-06)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot at ground level. Two orange arrayán roots in dark mud fill the foreground; a small fixed-blade knife with a green painted wooden handle and a V-shaped notch carved near the end of the handle is falling between them, blade first. In the blurred background, a small dark grey Chiloé fox with rust-brown legs, short muzzle, thick dusky fur, round amber-yellow eyes stands among ferns in the mist. Cold light from frame left. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 2.5-second shot. The knife lands between the two roots and lies still. In the blurred background the fox turns and trots away into the mist until it disappears. The knife stays in focus until the end. A soft thud on wood, wind through the trees. No subtitles, no background music.
```

## P01-07 · La mano vacía
- Modo: imagen a video (referencias: cuadro inicial P01-07)
- Duración: 1,5 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot from above. A child's open empty hand, palm down, resting on dark mud, the cuff of an oversized hand-knitted red wool sweater, dark corduroy trousers, small black rubber boots at the edge of frame. Cold grey dusk light from frame left. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 1.5-second shot. The child's fingers slowly close into a loose fist on the mud and stay still. The wind dies down. No subtitles, no background music.
```

## P01-08 · El cepillo
- Modo: imagen a video (referencias: cuadro inicial P01-08)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot from slightly above, the hand in the same place of the frame as the previous shot. An adult man's hand with a small white scar across the knuckles, in the rolled-up sleeve of a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, grips an old wooden hand plane with a dark worn handle at the start of a long pale plank on a workbench. Cold grey daylight from the open door. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 2-second shot. The hand pushes the plane along the plank; a long curl of wood shaving rises; the hand stops at the end of the plank and holds. Plane hissing on wood; off screen, a metal chain drags on the floor. No subtitles, no background music.
```

## P01-09 · El candado
- Modo: imagen a video (referencias: cuadro inicial P01-09, cara de Rodrigo)
- Duración: 3,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical medium close-up at eye level, frontal. Inside a wooden boat-building shed on a beach with a corrugated zinc roof, half-built wooden fishing boat on blocks with its bow toward a wide open door, long workbench along the side wall under a single hanging bulb. A 37-year-old Chilean man, tall and broad-shouldered, square clean-shaven jaw, light tanned skin, short neat chestnut hair with a side part, thin straight eyebrows, wearing a clean unbranded navy-blue rain jacket, white collared shirt, dark jeans, polished brown leather boots, stands beside the bow of the boat, both hands on a heavy galvanized chain with a plain unbranded steel padlock wrapped around the bow, the padlock still open. Cold grey daylight from the open door at his right. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static medium close-up, one continuous 3.5-second shot. He snaps the padlock shut with a click, lets go and turns his head to look toward frame left, at someone working off screen. He says in Spanish with a soft southern Chilean accent from Chiloé, casual and smug: "Mi papá te da hasta el viernes, Cárcamo." He holds his look until the end. No subtitles, no background music.
```

## P01-10 · Elías no levanta la vista
- Modo: imagen a video (referencias: cuadro inicial P01-10, cara de Elías)
- Duración: 3,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, three-quarter angle. A 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, bends over a workbench pushing an old wooden hand plane with a dark worn handle along a plank, eyes on the wood. Cold grey daylight from the door lights the right half of his face. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 3.5-second shot. He keeps planing without looking up, finishes the stroke and rests the plane still on the plank. He says in Spanish with a soft southern Chilean accent from Chiloé, low and calm, eyes on the wood: "Dígale a don Clemente que el viernes le pago." Plane hissing on wood. No subtitles, no background music.
```

## P01-11 · ¿Con aserrín?
- Modo: imagen a video (referencias: cuadro inicial P01-11, cara de Rodrigo)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, slight low angle. A 37-year-old Chilean man, tall and broad-shouldered, square clean-shaven jaw, light tanned skin, short neat chestnut hair with a side part, thin straight eyebrows, wearing a clean unbranded navy-blue rain jacket, white collared shirt, dark jeans, polished brown leather boots, stands inside a wooden boat shed, smirking, looking down toward frame left. Cold grey daylight from the open door. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2.5-second shot. He takes one step toward the camera, still smirking, and stops, looking down. He says in Spanish with a soft southern Chilean accent from Chiloé, mocking: "¿Con qué vai a pagar? ¿Con aserrín?" He holds the smirk. No subtitles, no background music.
```

## P01-12 · Le quita el cepillo
- Modo: imagen a video (referencias: cuadro inicial P01-12, cara de Elías, cara de Rodrigo)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical medium shot, both men in profile at a workbench. On the left, a 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, both hands resting on an old wooden hand plane with a dark worn handle on a plank. On the right, a taller 37-year-old Chilean man, tall and broad-shouldered, square clean-shaven jaw, light tanned skin, short neat chestnut hair with a side part, thin straight eyebrows, wearing a clean unbranded navy-blue rain jacket, white collared shirt, dark jeans, polished brown leather boots, reaching toward the plane. Cold grey daylight from the open door at frame right. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static medium shot, one continuous 2-second shot. The taller man lifts the plane from under the other man's hands and throws it toward the open door, out of frame right. The bearded man's hands stay open on the plank, still. Only these two men in the shed. No subtitles, no background music.
```

## P01-13 · El cepillo en el barro
- Modo: imagen a video (referencias: cuadro inicial P01-13)
- Duración: 1,5 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot at ground level on a grey beach of mud and pebbles, the open door of a wooden shed blurred behind. An old wooden hand plane with a dark worn handle in mid-air just above the mud. Overcast grey daylight. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 1.5-second shot. The plane drops into the mud, sinks halfway and stays still. A dull wet thud. No subtitles, no background music.
```

## P01-14 · El formón
- Modo: imagen a video (referencias: cuadro inicial P01-14, cara de Elías)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, three-quarter angle. A 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, stands at a workbench with empty hands resting on a plank, eyes on the wood, not looking at the door. Cold grey daylight from the door. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2.5-second shot. Without looking toward the door, he takes a chisel from a drawer under the bench and sets it on the same plank; he starts working and holds his eyes on the wood until the end. Chisel biting into wood. No subtitles, no background music.
```

## P01-15 · Aurora en el portón
- Modo: imagen a video (referencias: cuadro inicial P01-15, cara de Aurora)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical medium shot from inside the shed, frontal. A 31-year-old Chilean woman, heart-shaped face, strong dark arched eyebrows, large dark brown eyes, long straight black hair in a thick braid over her right shoulder, warm brown skin, freckles across her nose, wearing a mustard-yellow knitted wool cardigan over a black turtleneck, dark wide-leg trousers, short black rubber boots, stands in the wide open door of a wooden boat shed with a grey beach behind her, arms crossed, looking toward frame left. Soft backlight from the beach, her face lit by grey bounce light. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static medium shot, one continuous 2-second shot. She looks toward frame left, then lowers her eyes to the mud in front of the door, and holds still, arms crossed, lips closed. Low surf, a chisel working off screen. No subtitles, no background music.
```

## P01-16 · Vamos, Aurora
- Modo: imagen a video (referencias: cuadro inicial P01-16, cara de Rodrigo)
- Duración: 3 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. A 37-year-old Chilean man, tall and broad-shouldered, square clean-shaven jaw, light tanned skin, short neat chestnut hair with a side part, thin straight eyebrows, wearing a clean unbranded navy-blue rain jacket, white collared shirt, dark jeans, polished brown leather boots, inside a wooden boat shed, facing the camera and the open door, grey daylight on his face. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 3-second shot. He tilts his head toward the door, calling her, and waits. He says in Spanish with a soft southern Chilean accent from Chiloé, dismissive: "Vamos, Aurora. Aquí no hay nada que comprar." He holds, waiting. No subtitles, no background music.
```

## P01-17 · Aurora recoge el cepillo
- Modo: imagen a video (referencias: cuadro inicial P01-17, cara de Aurora)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical medium shot, three-quarter angle. On a grey beach of mud just outside a wooden shed, a 31-year-old Chilean woman, heart-shaped face, strong dark arched eyebrows, large dark brown eyes, long straight black hair in a thick braid over her right shoulder, warm brown skin, freckles across her nose, wearing a mustard-yellow knitted wool cardigan over a black turtleneck, dark wide-leg trousers, short black rubber boots, crouches over an old wooden hand plane with a dark worn handle half sunk in the mud. Overcast grey daylight. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static medium shot, one continuous 2-second shot. She pulls the plane out of the mud with one hand and stays crouched, holding it, eyes on the tool. The mud releases with a wet sound. No subtitles, no background music.
```

## P01-18 · El cepillo en el banco
- Modo: imagen a video (referencias: cuadro inicial P01-18)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot from slightly above. A woman's hand in the sleeve of a mustard-yellow knitted wool cardigan over a black turtleneck, dark wide-leg trousers, short black rubber boots holds a muddy old wooden hand plane with a dark worn handle just above a workbench, next to a pale plank. Cold grey daylight from the door. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 2-second shot. The hand sets the muddy plane down on the bench beside the plank and leaves frame. The plane stays still. Wood on wood. No subtitles, no background music.
```

## P01-19 · Rodrigo la mira
- Modo: imagen a video (referencias: cuadro inicial P01-19, cara de Rodrigo)
- Duración: 1,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. A 37-year-old Chilean man, tall and broad-shouldered, square clean-shaven jaw, light tanned skin, short neat chestnut hair with a side part, thin straight eyebrows, wearing a clean unbranded navy-blue rain jacket, white collared shirt, dark jeans, polished brown leather boots, inside a wooden boat shed, a faint smirk, eyes lowered toward frame left at the workbench. Cold grey daylight. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 1.5-second shot. The smirk fades and his jaw tightens; he holds still, staring at the bench. Footsteps walking away in the mud. No subtitles, no background music.
```

## P01-20 · El viejo seco
- Modo: imagen a video (referencias: cuadro inicial P01-20, cara de Elías, cara de Fermín)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical medium shot, frontal, deep focus. Inside a wooden boat-building shed on a beach with a corrugated zinc roof, half-built wooden fishing boat on blocks with its bow toward a wide open door, long workbench along the side wall under a single hanging bulb, at night. In the foreground, a 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, bends over the workbench under the warm bulb. In the background, framed in the dark open door, an elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots, stands still while heavy rain pours behind him; the poncho is completely dry. Warm bulb light on the bench, blue-black night with glittering rain in the doorway. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static medium shot, one continuous 2.5-second shot. The bearded man stops working, lifts his head and holds, looking at the old man in the doorway. The old man does not move; rain falls behind him but never touches him. Heavy rain drumming on a zinc roof. No subtitles, no background music.
```

## P01-21 · Está cerrado
- Modo: imagen a video (referencias: cuadro inicial P01-21, cara de Elías)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, three-quarter angle. A 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, stands at a workbench at night holding a chisel, looking toward frame right. Warm hanging bulb from upper frame left. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2-second shot. Still holding the chisel, he says in Spanish with a soft southern Chilean accent from Chiloé, flat: "Está cerrado, caballero." He holds his look toward frame right. Rain on the roof. No subtitles, no background music.
```

## P01-22 · Para mí no
- Modo: imagen a video (referencias: cuadro inicial P01-22, cara de Fermín)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. An elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots, stands just inside a wooden shed at night, rain falling in the dark doorway behind him, his poncho dry. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2-second shot. He takes one step forward into the bulb light and stops, looking toward frame left. He says in Spanish with a soft southern Chilean accent from Chiloé, slow and quiet: "Para mí no." He holds. No subtitles, no background music.
```

## P01-23 · El cuchillo vuelve
- Modo: imagen a video (referencias: cuadro inicial P01-23)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot from above. An old wrinkled hand emerging from the edge of a heavy undyed grey wool poncho, dark knitted cap, worn leather boots holds a small fixed-blade knife with a green painted wooden handle and a V-shaped notch carved near the end of the handle, rusted, with dried mud on the handle, just above a workbench. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 2.5-second shot. The old hand lays the rusted knife on the bench and withdraws under the poncho. The knife stays still. Metal on wood, rain on the roof. No subtitles, no background music.
```

## P01-24 · La muesca
- Modo: imagen a video (referencias: cuadro inicial P01-24)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot from above. A man's hand with a small white scar across the knuckles reaches toward a small fixed-blade knife with a green painted wooden handle and a V-shaped notch carved near the end of the handle, rusted, with dried mud, lying on a workbench. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
One continuous 2.5-second shot. Slow push-in to the notch. The hand picks up the knife; the thumb slides along the handle into the V-shaped notch and stops there, still. Rain on the roof. No subtitles, no background music.
```

## P01-25 · Se me perdió
- Modo: imagen a video (referencias: cuadro inicial P01-25, cara de Elías)
- Duración: 3 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. A 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, holds a small fixed-blade knife with a green painted wooden handle and a V-shaped notch carved near the end of the handle, rusted, at chest height, eyes on the handle. Warm hanging bulb from upper frame left. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 3-second shot. Eyes on the knife, he says in Spanish with a soft southern Chilean accent from Chiloé, almost a whisper: "Este se me perdió en el arrayanal." He keeps his eyes on the handle until the end. No subtitles, no background music.
```

## P01-26 · Cuando me soltó del lazo
- Modo: imagen a video (referencias: cuadro inicial P01-26, cara de Fermín)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. An elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots, hands hidden under the poncho, looks toward frame left. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2.5-second shot. Without moving, he says in Spanish with a soft southern Chilean accent from Chiloé, calm: "Cuando me soltó del lazo." He holds his gaze. No subtitles, no background music.
```

## P01-27 · Ojos amarillos
- Modo: imagen a video (referencias: cuadro inicial P01-27, cara de Fermín)
- Duración: 1,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical extreme close-up of the eyes, frontal. An elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, his eyes filling the frame. Warm bulb light from above, a small glint in both eyes. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static extreme close-up, one continuous 1.5-second shot. His irises turn bright amber-yellow, like a fox's; he blinks once and they return to amber-brown. He holds still. The rain sound drops away for a moment. No subtitles, no background music.
```

## P01-28 · Le debo
- Modo: imagen a video (referencias: cuadro inicial P01-28, cara de Fermín)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. An elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots, eyes lowered to the workbench. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2.5-second shot. His shoulders sink a little. He says in Spanish with a soft southern Chilean accent from Chiloé, tired: "Le debo. Y me queda poco." He holds still, eyes down. The rain returns. No subtitles, no background music.
```

## P01-29 · El anillo
- Modo: imagen a video (referencias: cuadro inicial P01-29, cara de Fermín)
- Duración: 4 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical medium close-up, three-quarter angle. An elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots, stands at a workbench, his right hand holding a plain hand-carved wooden ring of bright orange arrayán wood, smooth and slightly uneven just above the wood. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static medium close-up, one continuous 4-second shot. 0–1.5 s: he sets the ring on the bench and pushes it with one finger toward frame left. 1.5–4 s: his hand rests beside it as he says in Spanish with a soft southern Chilean accent from Chiloé, slow: "Cuide a mi hija. Cásese con ella, si ella quiere." He holds still. No subtitles, no background music.
```

## P01-30 · De vuelta
- Modo: imagen a video (referencias: cuadro inicial P01-30)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot from above. On a workbench, a plain hand-carved wooden ring of bright orange arrayán wood, smooth and slightly uneven lies between a younger man's hand with a small white scar across the knuckles and an old wrinkled hand. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 2-second shot. The younger hand pushes the ring back across the bench until it touches the old hand, then withdraws. The old hand stays still. Wood sliding on wood. No subtitles, no background music.
```

## P01-31 · No me caso por una deuda
- Modo: imagen a video (referencias: cuadro inicial P01-31, cara de Elías)
- Duración: 3 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. A 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, looks straight ahead toward frame right, jaw set. Warm hanging bulb from upper frame left. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 3-second shot. He says in Spanish with a soft southern Chilean accent from Chiloé, firm without raising his voice: "Yo no me caso por una deuda, caballero." He holds still. No subtitles, no background music.
```

## P01-32 · Que la cuide
- Modo: imagen a video (referencias: cuadro inicial P01-32, cara de Fermín)
- Duración: 3 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. An elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots, holds the gaze of someone at frame left, serious. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 3-second shot. He says in Spanish with a soft southern Chilean accent from Chiloé, slow: "No le pido eso. Le pido que la cuide." He holds his gaze. No subtitles, no background music.
```

## P01-33 · Junto al cepillo
- Modo: imagen a video (referencias: cuadro inicial P01-33)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: seedance

### Cuadro inicial
```text
9:16 vertical detail shot from above. On a workbench, a muddy old wooden hand plane with a dark worn handle rests near the edge; an old wrinkled hand holds a plain hand-carved wooden ring of bright orange arrayán wood, smooth and slightly uneven just above the wood beside it. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static detail shot, one continuous 2-second shot. The old hand sets the ring down next to the muddy plane and withdraws. The two objects stay alone on the bench. Rain on the roof. No subtitles, no background music.
```

## P01-34 · Se llama Aurora
- Modo: imagen a video (referencias: cuadro inicial P01-34, cara de Fermín)
- Duración: 2,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. An elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots, looks toward frame left. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 2.5-second shot. He says in Spanish with a soft southern Chilean accent from Chiloé, quiet: "Usted ya la vio. Se llama Aurora." He holds still. No subtitles, no background music.
```

## P01-35 · Elías mira el cepillo
- Modo: imagen a video (referencias: cuadro inicial P01-35, cara de Elías)
- Duración: 1,5 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, three-quarter angle, slight high angle. A 35-year-old Chilean man, lean wiry build, long narrow face, short dark beard, deep-set brown eyes, straight nose with a slight bump, thick wavy black hair pushed back, weathered olive skin, wearing a faded grey wool vest over a rolled-up dark green flannel shirt, brown work trousers, black rubber boots, at a workbench at night, eyes still on someone at frame right. Warm hanging bulb from upper frame left. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
Static close-up, one continuous 1.5-second shot. He lowers his eyes to the bench and holds, looking down, lips closed. Rain on the roof. No subtitles, no background music.
```

## P01-36 · El sábado
- Modo: imagen a video (referencias: cuadro inicial P01-36, cara de Fermín)
- Duración: 3 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, frontal. An elderly Chilean man in his mid-seventies, small and wiry, deeply lined bronze skin, sharp narrow nose, sparse white beard, long white hair tied low at the nape, amber-brown eyes, wearing a heavy undyed grey wool poncho, dark knitted cap, worn leather boots, looks toward frame left. Warm bulb light from above. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

### Video
```text
One continuous 3-second shot. Slow push-in from close-up to an extreme close-up of his face. He says in Spanish with a soft southern Chilean accent from Chiloé, slow and final: "El sábado se casa con el hijo de don Clemente." He holds completely still after the last word. No subtitles, no background music.
```
