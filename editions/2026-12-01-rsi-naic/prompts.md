# Poster prompts

Two options, two providers. Both texts were verified letter for letter on the returned image.

## A. Editorial cover, GPT Image 2.6 Sunburst

Model `gpt-image-2.6-sunburst`, `1536x1920`, `quality high`, `output_format png`.

```
A high-end editorial magazine cover photograph, vertical 4:5. A vast dark marble government hall with a long polished conference table running across the frame. Twelve empty black leather chairs sit in a row along the table, facing the viewer. Above the table hangs a colossal glowing magenta ring made of recursive arrows, a perfect circular loop of light, casting a soft magenta reflection on the polished table. One thin shaft of bone-white light falls from above. Palette: graphite, bone white, magenta, brass. Graphite grade, cinematic, restrained, no people, no clutter. At the top of the frame, tall condensed bone-white capital letters read EXACTLY 'LOOP O KOMITE?' once. Below it, a small magenta kicker in mono capital letters reads EXACTLY 'RSI AT ANG NAIC' once. The bottom right corner is empty and darker. No other words, no logos, no watermarks, no signatures.
```

Returned in 38.7 s. Headline and kicker correct. Twelve chairs visible. VCPH wordmark composited in code at the bottom right.

## B. Magazine cover, Gemini Nano Banana 2.1

Model `gemini-nano-banana-2.1`, `imageConfig.aspectRatio 4:5`, `responseModalities ["IMAGE"]`.

```
A high-end editorial magazine cover photograph, vertical 4:5. An invented Filipino government official in a dark barong, seen from behind, stands at the head of a long polished conference table, facing a colossal glowing magenta ring made of recursive arrows on the far wall. Twelve empty black leather chairs line the table. The official's face is not visible. Dark marble hall, one shaft of bone-white light, palette graphite, bone white, magenta, brass. At the top of the frame, tall condensed bone-white capital letters read EXACTLY 'LOOP O KOMITE?' once. Below it, a small magenta mono capital kicker reads EXACTLY 'RSI AT ANG NAIC'. The bottom right corner is empty and darker. No other words, no logos, no watermarks.
```

Returned 928x1152 in 14.1 s. Headline and kicker correct. Twelve chairs around the table. Face not visible. VCPH wordmark composited in code at the bottom right.

## Notes

- No Higgsfield image generation. The standing rule keeps images on the OpenAI and Gemini keys and reserves Higgsfield credits for video.
- Both posters carry the same headline so the essay and the image say the same thing.
- A is the recommended editorial option. B is the clickbait and reach option.
