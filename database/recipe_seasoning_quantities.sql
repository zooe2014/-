-- Suggested seasoning quantities supplied by the project owner.
-- Apply after all recipe imports. Notes retain preparation context.
-- XO 醬炒空心菜 / 鹽 | 約 2.5g，視 XO 醬鹹度微調
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-b977aaaa68a2ef38') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 人蔘雞湯 / 鹽 | 約 7.5g，上桌前依湯量試味調整
UPDATE recipe_seasonings SET quantity_value='1.5', quantity_text='1.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-92c72895cef2f15c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 冬粉蝦煲 / 白胡椒 | 約 0.6g，起鍋前撒入提香
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-fdc938ad9841540a') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='white-pepper');
-- 剝皮辣椒雞湯 / 鹽 | 約 2.5g，剝皮辣椒湯汁已有鹹度
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-a8a7781bb9a83406') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 原味泡芙 / 鹽 | 約 1.2g，煮麵糊時加入平衡甜味
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-40340ca561205546') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 可頌 / 奶油 | 麵糰用 15g + 裹入用 100g（合計 115g）
UPDATE recipe_seasonings SET quantity_value='115.0', quantity_text='115 g', unit='g' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-d320e90cf31dae79') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='butter');
-- 司康 / 鹽 | 約 2.5g，混入麵粉中
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-19175e730e91b60c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 味噌烤鮭魚 / 白芝麻 | 約 3g，烤後撒表面裝飾
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-40502983a1b8bdf8') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame');
-- 唐揚雞 / 食用油 | 半煎炸／油炸用油量，可依鍋具調整
UPDATE recipe_seasonings SET quantity_value='300.0', quantity_text='300 ml', unit='ml' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-3c6494e002569770') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='cooking-oil');
-- 地瓜薯條 / 食用油 | 約 22ml（原 1~2 大匙取中值，氣炸可減量）
UPDATE recipe_seasonings SET quantity_value='1.5', quantity_text='1.5 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-70fd1cf776aaf02b') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='cooking-oil');
-- 大阪燒 / 美乃滋 | 約 30g，擠網狀淋面
UPDATE recipe_seasonings SET quantity_value='2.0', quantity_text='2 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-37676eb761b319ed') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='docx-s-a83c9d1d10');
-- 奶油培根義大利麵 / 黑胡椒 | 約 1.2g，起鍋現磨
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-97dbe89dddfaf657') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 奶油鮭魚義大利麵 / 鹽 | 約 2.5g，另煮麵水需加鹽
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-af2400d95167a818') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 奶油鮭魚義大利麵 / 黑胡椒 | 約 1.2g，起鍋現磨
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-af2400d95167a818') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 安東燉雞 / 黑胡椒 | 約 1.2g，收汁後提味
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-a5d415fce608b4ea') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 巧克力軟餅乾 / 鹽 | 約 2.5g，中和巧克力甜膩
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-221b7f253bd60f87') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 布朗尼 / 鹽 | 約 2.5g，提襯可可風味
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-f75b7aca7ac2886e') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 拿坡里義大利麵 / 鹽 | 約 2.5g，視番茄醬鹹度調整
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-e6a56b98235c1a7d') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 拿坡里義大利麵 / 黑胡椒 | 約 0.6g，拌炒時加入
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-e6a56b98235c1a7d') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 明太子義大利麵 / 黑胡椒 | 約 0.6g，拌勻後點綴
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-f3dbe8c5400c67d8') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 曲奇餅乾 / 鹽 | 約 1.2g，與奶油糖霜打勻
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-32c4399882b21bf8') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 月亮蝦餅 / 白胡椒 | 約 1.2g，拌入蝦漿去腥
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-8eee3bb02ca8b48d') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='white-pepper');
-- 月亮蝦餅 / 鹽 | 約 2.5g，拌入蝦漿調味
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-8eee3bb02ca8b48d') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 椒麻雞 / 香油 | 約 4.5ml，拌入椒麻醬汁提香
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-a7873815ed4e9cc9') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame-oil');
-- 檸檬塔 / 奶油 | 塔皮 50g + 檸檬餡 30g（合計 80g）
UPDATE recipe_seasonings SET quantity_value='80.0', quantity_text='80 g', unit='g' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-ceb5e1b9e238885b') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='butter');
-- 檸檬塔 / 鹽 | 約 1.2g，塔皮用
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-ceb5e1b9e238885b') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 檸檬磅蛋糕 / 檸檬汁 | 麵糊 20ml + 糖霜/淋面 10ml（合計 30ml）
UPDATE recipe_seasonings SET quantity_value='30.0', quantity_text='30 ml', unit='ml' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-9c33673981341607') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='lemon-juice');
-- 歐姆蛋 / 鹽 | 約 1.2g，打入蛋液拌勻
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-591faff9456cfbd9') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 歐姆蛋 / 黑胡椒 | 約 0.6g，蛋液或出鍋後撒入
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-591faff9456cfbd9') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 法式洋蔥湯 / 鹽 | 約 5g，依高湯鹹度調整
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-4dad53d4ebc426dd') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 法式洋蔥湯 / 黑胡椒 | 約 1.2g，起鍋前加入
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-4dad53d4ebc426dd') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 泡菜炒飯 / 香油 | 約 4.5ml，起鍋前沿鍋邊嗆香
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-96622f2359c98a48') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame-oil');
-- 海鮮煎餅 / 鹽 | 約 2.5g，混入粉漿
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-520d37f0daccb0cb') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 涼拌小黃瓜 / 白芝麻 | 約 3g，拌勻或裝盤撒上
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-c662a46d446ade7d') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame');
-- 涼拌小黃瓜 / 鹽 | 約 5g，殺青去澀兼調味（視情況沖洗）
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-c662a46d446ade7d') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 火腿炒飯 / 鹽 | 約 2.5g，視火腿鹹度調整
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-74bf8d8ebd3dc6d6') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 炸蝦天婦羅 / 食用油 | 油炸用油量，可依鍋徑調整
UPDATE recipe_seasonings SET quantity_value='400.0', quantity_text='400 ml', unit='ml' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-4f6240670bb49aca') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='cooking-oil');
-- 煎蛋捲 / 食用油 | 約 15ml，煎蛋防沾
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-1bcb06fed865df7a') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='cooking-oil');
-- 煎蛋捲 / 鹽 | 約 1.2g，打入蛋液
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-1bcb06fed865df7a') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 熱狗堡 / 番茄醬 | 約 22g，依口味擠上
UPDATE recipe_seasonings SET quantity_value='1.5', quantity_text='1.5 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-0e1df5a942441c71') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='docx-s-8a81086260');
-- 熱狗堡 / 美乃滋 | 約 15g，依口味擠上
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-0e1df5a942441c71') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='docx-s-a83c9d1d10');
-- 牛排 / 鹽 | 約 5g，煎前雙面抹勻（依厚度調整）
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-1dad319dfd997e67') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 牛排 / 黑胡椒 | 約 1.2g，建議靜置或起鍋後再撒防焦
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-1dad319dfd997e67') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 牛肉湯飯 / 白胡椒 | 約 0.6g，上桌前撒入
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-a32e572afb3af7ea') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='white-pepper');
-- 牛肉湯飯 / 鹽 | 約 5g，依湯底鹹度調整
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-a32e572afb3af7ea') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 玉米濃湯 / 鹽 | 約 2.5g，起鍋前調味
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-fd38ea8a95d048b8') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 玉米濃湯 / 黑胡椒 | 約 0.6g，盛碗後撒上
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-fd38ea8a95d048b8') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 番茄肉醬義大利麵 / 鹽 | 約 2.5g，燉醬時調整
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-001b49820148d0c2') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 番茄肉醬義大利麵 / 黑胡椒 | 約 1.2g，燉醬或起鍋後加入
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-001b49820148d0c2') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 白醬義大利麵 / 鹽 | 約 2.5g，視起司與培根鹹度調整
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-b4ee4ea8b8440104') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 白醬義大利麵 / 黑胡椒 | 約 1.2g，拌醬時加入
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-b4ee4ea8b8440104') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 皮蛋瘦肉粥 / 鹽 | 約 5g，皮蛋與瘦肉醃料已有鹹度
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-5c5ff048435e0bd4') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 石鍋拌飯 / 白芝麻 | 約 3g，拌飯前撒上
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-7bac100e93640652') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame');
-- 石鍋拌飯 / 香油 | 約 15ml，拌飯增香
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-7bac100e93640652') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame-oil');
-- 紅豆湯 / 鹽 | 約 1.2g，起鍋前提甜
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-d03eb6e12b9d99f5') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 紅酒燉牛肉 / 鹽 | 約 5g，燉煮尾聲試味調整
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-7a96be1b5a3c04a7') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 紅酒燉牛肉 / 黑胡椒 | 約 1.2g，燉煮時加入
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-7a96be1b5a3c04a7') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 紐奧良烤雞翅 / 黑胡椒 | 約 1.2g，醃料用
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-05df41c3595efee4') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 絲瓜蛤蠣湯 / 香油 | 約 2.2ml，起鍋前滴入
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-111a50d68340443c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame-oil');
-- 絲瓜蛤蠣湯 / 鹽 | 約 2.5g，蛤蠣自帶鹹度需先試味
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-111a50d68340443c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 蒜味奶油蝦 / 黑胡椒粉 | 約 1.2g，拌炒收汁
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-93ff5f414e67edb9') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='docx-s-f9c376faf6');
-- 蘿蔔排骨湯 / 鹽 | 約 5g，起鍋前調整
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-6de98841fdbe1ab1') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 蚵仔煎 / 食用油 | 約 22ml，煎餅用
UPDATE recipe_seasonings SET quantity_value='1.5', quantity_text='1.5 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-87d55fd60959a932') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='cooking-oil');
-- 蚵仔煎 / 鹽 | 約 1.2g，粉漿調味
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-87d55fd60959a932') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 蛋包飯 / 鹽 | 約 2.5g，炒飯與蛋液合計參考
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-0a3bebabef47966c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 蛋餅 / 醬油膏 | 約 15g，沾醬用
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-0eee121563c62e08') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='thick-soy-sauce');
-- 蛤蠣湯 / 鹽 | 約 2.5g，視蛤蠣釋放鹹度調整
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-2c5aaf87a501176c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 蜜汁叉燒 / 醬油膏 | 約 45g，醃製與刷醬用（原 3 匙對應 tbsp）
UPDATE recipe_seasonings SET quantity_value='3.0', quantity_text='3 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-d40009b3ae113009') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='thick-soy-sauce');
-- 蜜汁叉燒 / 黑糖 | 約 12g，增色與焦糖香
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-d40009b3ae113009') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='docx-s-2e877210d1');
-- 豆漿冷麵 / 白芝麻 | 約 3g，撒在冷麵上
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-ff34166c9423db06') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame');
-- 豆漿冷麵 / 鹽 | 約 2.5g，拌入豆漿湯底
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-ff34166c9423db06') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 貢丸玉米湯 / 鹽 | 約 2.5g，貢丸已有鹹度
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-1f154ac342fe38ec') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 關東煮 / 鹽 | 約 2.5g，依柴魚高湯鹹度調整
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-9c6ff2207e38aa49') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 陽春麵 / 鹽 | 約 2.5g，依湯底與肉燥鹹度調整
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-828ac4e51e9cb60e') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 青醬義大利麵 / 鹽 | 約 2.5g，視青醬與帕瑪森起司鹹度調整
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-4b594593077d053c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 青醬義大利麵 / 黑胡椒 | 約 0.6g，拌勻後加入
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-4b594593077d053c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 韓式海帶湯 / 鹽 | 約 5g，依湯量微調
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-ba07682de2fa070b') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 韓式炸雞 / 鹽 | 約 2.5g，醃雞肉用
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-ae4a72f914448309') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 韓式炸雞 / 黑胡椒 | 約 1.2g，醃雞肉用
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-ae4a72f914448309') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='black-pepper');
-- 韓式糖餅 / 食用油 | 約 30ml，半煎炸用
UPDATE recipe_seasonings SET quantity_value='2.0', quantity_text='2 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-711dfb4fefada850') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='cooking-oil');
-- 韓式糖餅 / 鹽 | 約 1.2g，麵糰調味
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-711dfb4fefada850') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 韓式蒸蛋 / 香油 | 約 4.5ml，出鍋後淋上
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-0977db95f55fd841') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame-oil');
-- 韓式飯捲 / 香油 | 約 15ml，拌飯與刷海苔用
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tbsp', unit='tbsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-a41b8a1fb665889c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='sesame-oil');
-- 韓式飯捲 / 鹽 | 約 2.5g，拌飯調味
UPDATE recipe_seasonings SET quantity_value='0.5', quantity_text='0.5 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-a41b8a1fb665889c') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 鬆餅 / 鹽 | 約 1.2g，混入麵糊
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-bbe9c6cca56d13f9') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 鳳梨蝦球 / 食用油 | 油炸蝦球用油量
UPDATE recipe_seasonings SET quantity_value='300.0', quantity_text='300 ml', unit='ml' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-b656d8fa7c6026be') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='cooking-oil');
-- 鳳梨蝦球 / 鹽 | 約 1.2g，醃蝦仁用
UPDATE recipe_seasonings SET quantity_value='0.25', quantity_text='0.25 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-b656d8fa7c6026be') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
-- 鹹酥雞 / 食用油 | 油炸用油量，可依鍋具調整
UPDATE recipe_seasonings SET quantity_value='350.0', quantity_text='350 ml', unit='ml' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-8fdd663f043a7cc5') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='cooking-oil');
-- 麻油雞湯 / 鹽 | 約 5g，依米酒與湯量調整
UPDATE recipe_seasonings SET quantity_value='1.0', quantity_text='1 tsp', unit='tsp' WHERE recipe_id=(SELECT id FROM recipes WHERE slug='docx-5c953650ce8682f6') AND seasoning_id=(SELECT id FROM seasonings WHERE slug='salt');
