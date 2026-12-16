-- User-provided serving baselines. Original yield descriptions stay in
-- recipes.base_servings_text; these values define the serving-scaling ratio.
UPDATE recipes SET base_servings = 2 WHERE slug = 'user-quick-braised-fish';
UPDATE recipes SET base_servings = 2 WHERE slug = 'user-taiwanese-braised-pork';
UPDATE recipes SET base_servings = 2 WHERE slug = 'user-steamed-miso-sea-bass';
UPDATE recipes SET base_servings = 2 WHERE slug = 'user-stir-fried-cabbage';
UPDATE recipes SET base_servings = 2 WHERE slug = 'user-preserved-radish-omelet';

UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-40340ca561205546'; -- 原味泡芙
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-d320e90cf31dae79'; -- 可頌
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-19175e730e91b60c'; -- 司康
UPDATE recipes SET base_servings = 4 WHERE slug = 'docx-eb6752de2e09c06e'; -- 吐司
UPDATE recipes SET base_servings = 4 WHERE slug = 'docx-221b7f253bd60f87'; -- 巧克力軟餅乾
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-e74aa580c3159c7c'; -- 巧克力馬卡龍
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-331fc0421103f259'; -- 布丁
UPDATE recipes SET base_servings = 2 WHERE slug = 'docx-3392f5b2a66c854a'; -- 披薩
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-c2c4a36b2d99f429'; -- 日式團子
UPDATE recipes SET base_servings = 4 WHERE slug = 'docx-32c4399882b21bf8'; -- 曲奇餅乾
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-528cf7e12a74d39e'; -- 杯子蛋糕
UPDATE recipes SET base_servings = 2 WHERE slug = 'docx-ceb5e1b9e238885b'; -- 檸檬塔
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-c494d7f2aee37c5d'; -- 烤牛奶
UPDATE recipes SET base_servings = 2 WHERE slug = 'docx-7fbf5697e83e16e9'; -- 燒麻糬
UPDATE recipes SET base_servings = 2 WHERE slug = 'docx-95b94c8c6617e520'; -- 珍珠奶茶
UPDATE recipes SET base_servings = 4 WHERE slug = 'docx-ab0c98158982da44'; -- 瑪德蓮
UPDATE recipes SET base_servings = 4 WHERE slug = 'docx-b019094ce6e4245a'; -- 生巧克力
UPDATE recipes SET base_servings = 2 WHERE slug = 'docx-5100e4edac626df8'; -- 肉圓
UPDATE recipes SET base_servings = 4 WHERE slug = 'docx-c14ff865236f00cd'; -- 芋泥球
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-44d1ed4da5bd8904'; -- 芒果奶酪
UPDATE recipes SET base_servings = 2 WHERE slug = 'docx-c8f2164c7e5f230a'; -- 草莓大福
UPDATE recipes SET base_servings = 4 WHERE slug = 'docx-4ea85d35aca2160d'; -- 蘋果派
UPDATE recipes SET base_servings = 2 WHERE slug = 'docx-bec16a13bb78e6b7'; -- 蛋塔
UPDATE recipes SET base_servings = 3 WHERE slug = 'docx-711dfb4fefada850'; -- 韓式糖餅
UPDATE recipes SET base_servings = 2 WHERE slug = 'docx-bbe9c6cca56d13f9'; -- 鬆餅
