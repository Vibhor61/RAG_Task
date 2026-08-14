-- ============================================================
-- Seed data: Adaptive Retail RAG — Tool Layer
-- ============================================================
-- 10 brands · 4 categories · 26 products · 62 deals · 8 cards · 32 reward rules
--
-- Category ↔ Brand mapping (single-category brands):
--   electronics : Apple, Samsung, Sony
--   fashion     : Nike, Zara, Levi's
--   groceries   : Tata, Amul
--   travel      : MakeMyTrip, Yatra
-- ============================================================


-- ============================================================
-- PRODUCTS  (26)
-- ============================================================

-- ── electronics ─────────────────────────────────────────────
INSERT INTO products VALUES ('P001', 'iPhone 16',       'Apple',   'electronics', 'Apple iPhone 16 features the powerful A18 chip for blazing fast performance. It sports a 6.1-inch OLED Super Retina XDR display with vibrant colors. The advanced 48MP main camera captures stunning detail in any light. Designed for premium users seeking cutting-edge technology.');
INSERT INTO products VALUES ('P002', 'MacBook Air M3',  'Apple',   'electronics', 'The Apple MacBook Air is supercharged by the M3 chip with an 8-core CPU. It features a brilliant 15.3-inch Liquid Retina display for immersive visuals. Comes with 8GB RAM, 256GB SSD, and an impressive 18-hour battery life. A lightweight powerhouse for students and professionals.');
INSERT INTO products VALUES ('P003', 'iPad Air',        'Apple',   'electronics', 'Apple iPad Air is powered by the incredibly fast M2 chip for seamless multitasking. It offers a stunning 11-inch Liquid Retina display with P3 wide color. Equipped with 128GB storage and ultra-fast Wi-Fi connectivity. Ideal for digital artists and productivity on the go.');
INSERT INTO products VALUES ('P004', 'AirPods Pro 2',   'Apple',   'electronics', 'Apple AirPods Pro 2nd generation deliver exceptional audio driven by the H2 chip. Experience up to 2x more Active Noise Cancellation and adaptive transparency. Now features a USB-C charging case for universal convenience. Perfect for audiophiles and daily commuters.');
INSERT INTO products VALUES ('P005', 'Galaxy S24',      'Samsung', 'electronics', 'The Samsung Galaxy S24 is equipped with the Snapdragon 8 Gen 3 processor for top-tier gaming. It boasts a stunning 6.2-inch dynamic AMOLED 2X display with 120Hz refresh rate. Comes with 128GB of internal storage and advanced AI camera capabilities. A sleek flagship for power users.');
INSERT INTO products VALUES ('P006', 'Galaxy Tab S9',   'Samsung', 'electronics', 'Samsung Galaxy Tab S9 FE features the robust Exynos 1380 processor for smooth everyday tasks. The large 10.9-inch display provides a fantastic canvas for entertainment and creativity. Includes an S Pen in the box for precise note-taking and drawing. Great for media consumption and students.');
INSERT INTO products VALUES ('P007', 'WH-1000XM5',     'Sony',    'electronics', 'Sony WH-1000XM5 wireless headphones deliver industry-leading Active Noise Cancelling. They feature custom 30mm carbon fiber drivers for pristine high-resolution audio. Enjoy up to 30 hours of battery life on a single charge. Designed for frequent travelers and serious music lovers.');
INSERT INTO products VALUES ('P008', 'PlayStation 5',   'Sony',    'electronics', 'Sony PlayStation 5 Slim disc edition offers lightning-fast loading with an 825GB ultra-high-speed SSD. Powered by a custom AMD Zen 2 CPU for breathtaking 4K gaming experiences. Includes the innovative DualSense controller with haptic feedback. The ultimate console for next-gen gaming enthusiasts.');

-- ── fashion ─────────────────────────────────────────────────
INSERT INTO products VALUES ('P009', 'Air Max 270',         'Nike',    'fashion', 'Nike Air Max 270 men''s shoes feature an extra-large Max Air unit for maximum cushioning. The lightweight woven upper provides a breathable, comfortable fit. Designed with a sleek, running-inspired silhouette for everyday lifestyle wear. Perfect for sneaker enthusiasts seeking all-day comfort.');
INSERT INTO products VALUES ('P010', 'Dri-FIT T-Shirt',     'Nike',    'fashion', 'Nike Dri-FIT men''s training T-shirt uses advanced sweat-wicking technology to keep you dry. Made from soft, lightweight fabric that offers a relaxed, athletic fit. The classic crew neck design ensures maximum range of motion during workouts. An essential activewear piece for gym goers and runners.');
INSERT INTO products VALUES ('P011', 'Air Jordan 1 Mid',    'Nike',    'fashion', 'Nike Air Jordan 1 Mid SE shoes bring heritage style with premium leather construction. They feature classic Air-Sole cushioning in the heel for lightweight comfort. The iconic mid-top silhouette offers great ankle support and timeless street appeal. A must-have classic for basketball fans and style icons.');
INSERT INTO products VALUES ('P012', 'Linen Blazer',        'Zara',    'fashion', 'Zara men''s relaxed-fit linen blazer is tailored from breathable, high-quality linen fabric. It features a lightweight, unlined interior perfect for warmer seasons. Designed with a modern, unstructured cut for effortless smart-casual styling. An ideal wardrobe staple for summer weddings or casual Fridays.');
INSERT INTO products VALUES ('P013', 'Pleated Midi Skirt',  'Zara',    'fashion', 'Zara women''s pleated midi skirt features elegant accordion pleats that move beautifully. Crafted from lightweight, fluid fabric that offers a flattering A-line silhouette. Comes with a comfortable elasticated high waist for all-day wearability. A versatile piece perfect for both office wear and evening outings.');
INSERT INTO products VALUES ('P014', '501 Original Jeans',  'Levi''s', 'fashion', 'Levi''s 501 Original Fit men''s jeans are crafted from durable, mid-weight 100% cotton denim. They feature the iconic straight leg cut and signature button fly. Built with sturdy construction and copper rivets for long-lasting wear. The timeless classic denim for everyday rugged style.');
INSERT INTO products VALUES ('P015', 'Trucker Jacket',      'Levi''s', 'fashion', 'Levi''s classic trucker jacket is made from robust, heavyweight denim for lasting durability. It offers a standard regular fit with authentic point collar and button-flap pockets. The versatile wash makes it a perfect layering piece for any season. A quintessential American wardrobe staple for casual everyday wear.');

-- ── groceries ───────────────────────────────────────────────
INSERT INTO products VALUES ('P016', 'Tata Tea Gold 1 kg',        'Tata', 'groceries', 'Tata Tea Gold features a premium blend of gently rolled 15% long leaves. This 1 kg value pack delivers a rich, aromatic cup of tea every time. Sourced from the finest Assam estates to ensure superior quality and taste. A daily essential for Indian households seeking the perfect morning brew.');
INSERT INTO products VALUES ('P017', 'Tata Sampann Chana Dal 1 kg','Tata', 'groceries', 'Tata Sampann unpolished chana dal retains its natural goodness and essential nutrients. This 1 kg pack offers premium quality, uniform grains sourced from the best farms. It is rich in dietary fiber and plant-based protein. An excellent choice for wholesome, healthy home cooking.');
INSERT INTO products VALUES ('P018', 'Tata Salt 1 kg',            'Tata', 'groceries', 'Tata Salt is India''s trusted iodized salt, ensuring proper iodine intake for mental development. This 1 kg pack undergoes a rigorous vacuum evaporation process for guaranteed purity. The fine, free-flowing crystals dissolve easily in cooking. A fundamental culinary ingredient for every kitchen.');
INSERT INTO products VALUES ('P019', 'Amul Butter 500 g',         'Amul', 'groceries', 'Amul pasteurised butter is made from fresh cream and offers a rich, creamy taste. This 500 g block contains the classic 80% milk fat content for superior flavor. It includes natural ingredients and is lightly salted to perfection. A versatile household staple for baking, cooking, or spreading.');
INSERT INTO products VALUES ('P020', 'Amul Cheese Block 200 g',   'Amul', 'groceries', 'Amul processed cheese block provides a rich, mild, and savory flavor profile. The 200 g pack is easy to grate, melt, and slice for various culinary applications. Made with pure cow''s milk, it offers excellent calcium and protein content. Perfect for sandwiches, pizzas, and indulgent home snacks.');
INSERT INTO products VALUES ('P021', 'Amul Dark Chocolate 150 g', 'Amul', 'groceries', 'Amul dark chocolate contains 55% premium cocoa for a rich, bittersweet experience. This 150 g bar is crafted with high-quality cocoa beans for a smooth texture. It contains no vegetable fat, ensuring authentic chocolate flavor. A delightful treat for mature palates and baking enthusiasts.');

-- ── travel ──────────────────────────────────────────────────
INSERT INTO products VALUES ('P022', 'Goa Flight+Hotel Package',  'MakeMyTrip', 'travel', 'MakeMyTrip Goa 3N/4D flight and hotel package offers a complete tropical getaway. Includes round-trip economy flights and a stay at a premium 4-star beachside resort. The itinerary highlights daily buffet breakfast and complimentary airport transfers. Perfect for couples or families seeking a hassle-free beach vacation.');
INSERT INTO products VALUES ('P023', 'Kerala Houseboat Package',  'MakeMyTrip', 'travel', 'MakeMyTrip Kerala package features a serene 2N stay on a traditional premium houseboat. Includes all meals prepared fresh on board featuring authentic local cuisine. Glide through the beautiful backwaters of Alleppey with guided village walks. An idyllic romantic retreat for nature lovers and honeymooners.');
INSERT INTO products VALUES ('P024', 'Rajasthan Heritage Tour',   'MakeMyTrip', 'travel', 'MakeMyTrip Rajasthan 5N/6D heritage tour package covers Jaipur, Jodhpur, and Udaipur. It includes stays in premium heritage properties and daily guided sightseeing tours. Experience majestic forts, palaces, and a traditional desert safari. Ideal for travelers looking to explore India''s rich royal history.');
INSERT INTO products VALUES ('P025', 'Mumbai-Delhi Flight',       'Yatra',      'travel', 'Yatra Mumbai to Delhi one-way economy flight offers convenient morning and evening departures. The fare includes a standard 15 kg check-in baggage allowance and 7 kg cabin baggage. Experience a comfortable 2-hour direct journey with complimentary in-flight entertainment. A reliable travel option for business commuters and frequent flyers.');
INSERT INTO products VALUES ('P026', 'Europe Tour Package',       'Yatra',      'travel', 'Yatra 10N/11D Europe multi-country tour package covers France, Switzerland, and Italy. Highlights include the Eiffel Tower, Mount Titlis, and a scenic Venetian gondola ride. Includes international flights, 4-star accommodation, visa assistance, and all transfers. The ultimate comprehensive holiday for first-time visitors to Europe.');


-- ============================================================
-- DEALS  (62)
-- ============================================================
-- source types: offer, coupon, cashback  (card reward is computed, not stored)
--
-- discount deals  → deal_price = base_price - discount
-- cashback deals  → deal_price = base_price  (cashback received later)
-- ============================================================

-- ── Apple ───────────────────────────────────────────────────

-- iPhone 16  (base ₹79,999)
INSERT INTO deals VALUES ('D001', 'P001', 'coupon',    79999, 2000, 0,    77999, 'Use code APPLE2K at checkout for flat ₹2,000 off on iPhone 16. Valid on all color variants, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D002', 'P001', 'cashback',  79999, 0,    3000, 79999, 'Get ₹3,000 cashback credited to your account within 15 business days on iPhone 16 purchase. No coupon code required, applicable on all storage variants. Limited period festive offer.');
INSERT INTO deals VALUES ('D003', 'P001', 'offer',  79999, 5000, 0,    74999, 'Summer sale special — save ₹5,000 on iPhone 16 instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- MacBook Air M3  (base ₹1,14,900)
INSERT INTO deals VALUES ('D004', 'P002', 'coupon',     114900, 5000,  0,    109900, 'Apply coupon code MAC5K for a flat ₹5,000 discount on the MacBook Air M3. Applicable for all students and professionals. Offer valid until the end of the month.');
INSERT INTO deals VALUES ('D005', 'P002', 'offer', 114900, 7500,  0,    107400, 'Exclusive bank offer giving you ₹7,500 off instantly on the MacBook Air M3. Discount applies at checkout when using eligible credit cards. Valid for a limited period.');
INSERT INTO deals VALUES ('D006', 'P002', 'cashback',   114900, 0,     10000, 114900, 'Receive ₹10,000 cashback to your original payment method when buying the MacBook Air M3. Applicable on all configurations. Offer valid while promotional stocks last.');

-- iPad Air  (base ₹59,900)
INSERT INTO deals VALUES ('D007', 'P003', 'coupon',   59900, 3000, 0, 56900, 'Use code IPAD3K at checkout for flat ₹3,000 off on the iPad Air. Valid on all color variants, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D008', 'P003', 'offer', 59900, 4500, 0, 55400, 'Monsoon sale special — save ₹4,500 on iPad Air. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- AirPods Pro 2  (base ₹24,900)
INSERT INTO deals VALUES ('D009', 'P004', 'coupon',   24900, 1500, 0,    23400, 'Apply code PODS1500 for a flat ₹1,500 discount on AirPods Pro 2. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D010', 'P004', 'cashback', 24900, 0,    2000, 24900, 'Get ₹2,000 cashback credited to your account on AirPods Pro 2 purchase. No coupon code required, applicable immediately. Limited period festive offer.');

-- ── Samsung ─────────────────────────────────────────────────

-- Galaxy S24  (base ₹74,999)
INSERT INTO deals VALUES ('D011', 'P005', 'coupon',   74999, 3000, 0,    71999, 'Use code GALAXY3K at checkout for flat ₹3,000 off on Samsung Galaxy S24. Valid on all color variants, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D012', 'P005', 'cashback', 74999, 0,    8000, 74999, 'Get ₹8,000 cashback credited to your account within 15 business days on Samsung Galaxy S24 purchase. No coupon code required, applicable on all variants. Limited period festive offer.');
INSERT INTO deals VALUES ('D013', 'P005', 'offer', 74999, 6000, 0,    68999, 'Festive sale special — save ₹6,000 on Samsung Galaxy S24 instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- Galaxy Tab S9  (base ₹87,999)
INSERT INTO deals VALUES ('D014', 'P006', 'offer', 87999, 5000, 0, 82999, 'Exclusive bank offer giving you ₹5,000 off instantly on the Galaxy Tab S9. Discount applies at checkout when using eligible credit cards. Valid for a limited period.');
INSERT INTO deals VALUES ('D015', 'P006', 'coupon',     87999, 3000, 0, 84999, 'Use code TAB3K at checkout for flat ₹3,000 off on the Galaxy Tab S9. Valid on all color variants, single use per customer. Offer valid for a limited period.');

-- ── Sony ────────────────────────────────────────────────────

-- WH-1000XM5  (base ₹29,990)
INSERT INTO deals VALUES ('D016', 'P007', 'coupon',   29990, 2000, 0,    27990, 'Apply code SONY2K for a flat ₹2,000 discount on WH-1000XM5 headphones. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D017', 'P007', 'cashback', 29990, 0,    1500, 29990, 'Get ₹1,500 cashback credited to your account on WH-1000XM5 purchase. No coupon code required, applicable immediately. Limited period festive offer.');
INSERT INTO deals VALUES ('D018', 'P007', 'offer', 29990, 3500, 0,    26490, 'End-of-season sale special — save ₹3,500 on WH-1000XM5. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- PlayStation 5  (base ₹49,990)
INSERT INTO deals VALUES ('D019', 'P008', 'coupon', 49990, 2000, 0, 47990, 'Use code PS52K at checkout for flat ₹2,000 off on PlayStation 5. Valid on all console variants, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D020', 'P008', 'offer', 49990, 4000, 0, 45990, 'Bundle deal special — save ₹4,000 on PlayStation 5 instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- ── Nike ────────────────────────────────────────────────────

-- Air Max 270  (base ₹11,495)
INSERT INTO deals VALUES ('D021', 'P009', 'coupon',   11495, 1000, 0,   10495, 'Apply code NIKE1K for a flat ₹1,000 discount on Air Max 270 shoes. Applicable across all sizes. Offer valid until the end of the month.');
INSERT INTO deals VALUES ('D022', 'P009', 'offer', 11495, 1500, 0,    9995, 'Seasonal sale special — save ₹1,500 on Air Max 270. Discount applied automatically at checkout, no code needed. Available while stocks last.');
INSERT INTO deals VALUES ('D023', 'P009', 'cashback', 11495, 0,    800, 11495, 'Get ₹800 cashback credited to your wallet on Air Max 270 purchase. No coupon code required. Limited period offer.');

-- Dri-FIT T-Shirt  (base ₹2,495)
INSERT INTO deals VALUES ('D024', 'P010', 'coupon',   2495, 300, 0, 2195, 'Use code FIT300 at checkout for flat ₹300 off on Nike Dri-FIT T-Shirt. Valid on all colors, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D025', 'P010', 'offer', 2495, 500, 0, 1995, 'Season clearance special — save ₹500 on Nike Dri-FIT T-Shirt instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- Air Jordan 1 Mid  (base ₹14,995)
INSERT INTO deals VALUES ('D026', 'P011', 'coupon',   14995, 1000, 0,    13995, 'Apply code JORDAN1K for a flat ₹1,000 discount on Air Jordan 1 Mid. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D027', 'P011', 'cashback', 14995, 0,    1200, 14995, 'Get ₹1,200 cashback credited to your account on Air Jordan 1 Mid purchase. No coupon code required, applicable immediately. Limited period festive offer.');

-- ── Zara ────────────────────────────────────────────────────

-- Linen Blazer  (base ₹5,990)
INSERT INTO deals VALUES ('D028', 'P012', 'coupon',   5990, 500,  0, 5490, 'Use code ZARA500 at checkout for flat ₹500 off on Zara Linen Blazer. Valid on all sizes, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D029', 'P012', 'offer', 5990, 1000, 0, 4990, 'Summer sale special — save ₹1,000 on Zara Linen Blazer. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- Pleated Midi Skirt  (base ₹3,490)
INSERT INTO deals VALUES ('D030', 'P013', 'coupon',   3490, 300, 0,   3190, 'Apply code SKIRT300 for a flat ₹300 discount on Pleated Midi Skirt. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D031', 'P013', 'cashback', 3490, 0,   400, 3490, 'Get ₹400 cashback credited to your account on Pleated Midi Skirt purchase. No coupon code required. Limited period offer.');

-- ── Levi's ──────────────────────────────────────────────────

-- 501 Original Jeans  (base ₹4,299)
INSERT INTO deals VALUES ('D032', 'P014', 'coupon',   4299, 400, 0, 3899, 'Use code LEVI400 at checkout for flat ₹400 off on 501 Original Jeans. Valid on all sizes, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D033', 'P014', 'offer', 4299, 800, 0, 3499, 'End-of-season sale special — save ₹800 on 501 Original Jeans. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- Trucker Jacket  (base ₹7,999)
INSERT INTO deals VALUES ('D034', 'P015', 'coupon',   7999, 700,  0,   7299, 'Apply code TRUCK700 for a flat ₹700 discount on Trucker Jacket. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D035', 'P015', 'cashback', 7999, 0,    1500, 7999, 'Get ₹1,500 cashback credited to your account on Trucker Jacket purchase. No coupon code required, applicable immediately. Limited period festive offer.');
INSERT INTO deals VALUES ('D036', 'P015', 'offer', 7999, 1200, 0,   6799, 'Winter sale special — save ₹1,200 on Trucker Jacket instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- ── Tata ────────────────────────────────────────────────────

-- Tata Tea Gold 1 kg  (base ₹499)
INSERT INTO deals VALUES ('D037', 'P016', 'coupon',   499, 30, 0,  469, 'Use code TEA30 at checkout for flat ₹30 off on Tata Tea Gold 1 kg. Single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D038', 'P016', 'cashback', 499, 0,  25, 499, 'Get ₹25 cashback credited to your wallet on Tata Tea Gold 1 kg purchase. No coupon code required. Limited period offer.');

-- Tata Sampann Chana Dal 1 kg  (base ₹199)
INSERT INTO deals VALUES ('D039', 'P017', 'coupon', 199, 15, 0, 184, 'Apply code DAL15 for a flat ₹15 discount on Tata Sampann Chana Dal. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D040', 'P017', 'offer', 199, 25, 0, 174, 'Buy 2 get ₹25 off special on Tata Sampann Chana Dal. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- Tata Salt 1 kg  (base ₹28)
INSERT INTO deals VALUES ('D041', 'P018', 'coupon', 28, 3, 0, 25, 'Use code SALT3 at checkout for flat ₹3 off on Tata Salt 1 kg. Single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D042', 'P018', 'offer', 28, 5, 0, 23, 'Combo pack special — save ₹5 on Tata Salt 1 kg instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- ── Amul ────────────────────────────────────────────────────

-- Amul Butter 500 g  (base ₹275)
INSERT INTO deals VALUES ('D043', 'P019', 'coupon',   275, 20, 0,  255, 'Apply code BUTTER20 for a flat ₹20 discount on Amul Butter 500 g. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D044', 'P019', 'cashback', 275, 0,  30, 275, 'Get ₹30 cashback credited to your account on Amul Butter 500 g purchase. No coupon code required. Limited period offer.');

-- Amul Cheese Block 200 g  (base ₹125)
INSERT INTO deals VALUES ('D045', 'P020', 'coupon', 125, 10, 0, 115, 'Use code CHEESE10 at checkout for flat ₹10 off on Amul Cheese Block. Single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D046', 'P020', 'offer', 125, 15, 0, 110, 'Combo deal special — save ₹15 on Amul Cheese Block instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');

-- Amul Dark Chocolate 150 g  (base ₹175)
INSERT INTO deals VALUES ('D047', 'P021', 'coupon',   175, 15, 0,  160, 'Apply code CHOC15 for a flat ₹15 discount on Amul Dark Chocolate. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D048', 'P021', 'offer', 175, 25, 0,  150, 'Valentine sale special — save ₹25 on Amul Dark Chocolate. Discount applied automatically at checkout, no code needed. Available while stocks last.');
INSERT INTO deals VALUES ('D049', 'P021', 'cashback', 175, 0,  20, 175, 'Get ₹20 cashback credited to your wallet on Amul Dark Chocolate purchase. No coupon code required. Limited period offer.');

-- ── MakeMyTrip ──────────────────────────────────────────────

-- Goa Flight+Hotel Package  (base ₹25,999)
INSERT INTO deals VALUES ('D050', 'P022', 'coupon',   25999, 2000, 0,    23999, 'Use code GOA2K at checkout for flat ₹2,000 off on Goa Flight+Hotel Package. Valid for a minimum 3-night stay, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D051', 'P022', 'offer', 25999, 3500, 0,    22499, 'Monsoon special — save ₹3,500 on Goa Flight+Hotel Package instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');
INSERT INTO deals VALUES ('D052', 'P022', 'cashback', 25999, 0,    4000, 25999, 'Get ₹4,000 cashback credited to your account on Goa Flight+Hotel Package booking. No coupon code required, applicable immediately. Limited period festive offer.');

-- Kerala Houseboat Package  (base ₹18,500)
INSERT INTO deals VALUES ('D053', 'P023', 'coupon',     18500, 1500, 0, 17000, 'Apply code KERALA1500 for a flat ₹1,500 discount on Kerala Houseboat Package. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D054', 'P023', 'offer', 18500, 2000, 0, 16500, 'Exclusive bank offer giving you ₹2,000 off instantly on the Kerala Houseboat Package. Discount applies at checkout when using eligible credit cards. Valid for a limited period.');

-- Rajasthan Heritage Tour  (base ₹35,000)
INSERT INTO deals VALUES ('D055', 'P024', 'coupon',   35000, 3000, 0,    32000, 'Use code RAJ3K at checkout for flat ₹3,000 off on Rajasthan Heritage Tour. Valid on all dates, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D056', 'P024', 'offer', 35000, 5000, 0,    30000, 'Off-season special — save ₹5,000 on Rajasthan Heritage Tour instantly. Discount applied automatically at checkout, no code needed. Available while stocks last.');
INSERT INTO deals VALUES ('D057', 'P024', 'cashback', 35000, 0,    6000, 35000, 'Get ₹6,000 cashback credited to your account on Rajasthan Heritage Tour booking. No coupon code required, applicable immediately. Limited period festive offer.');

-- ── Yatra ───────────────────────────────────────────────────

-- Mumbai-Delhi Flight  (base ₹5,499)
INSERT INTO deals VALUES ('D058', 'P025', 'coupon',   5499, 500, 0,   4999, 'Apply code MUMDEL500 for a flat ₹500 discount on Mumbai-Delhi Flight. Offer valid for all customers. Limited period promotion.');
INSERT INTO deals VALUES ('D059', 'P025', 'cashback', 5499, 0,   700, 5499, 'Get ₹700 cashback credited to your account on Mumbai-Delhi Flight booking. No coupon code required. Limited period offer.');

-- Europe Tour Package  (base ₹1,85,000)
INSERT INTO deals VALUES ('D060', 'P026', 'coupon',     185000, 10000, 0, 175000, 'Use code EUR10K at checkout for flat ₹10,000 off on Europe Tour Package. Valid for a minimum 10-night itinerary, single use per customer. Offer valid for a limited period.');
INSERT INTO deals VALUES ('D061', 'P026', 'offer', 185000, 15000, 0, 170000, 'Exclusive bank offer giving you ₹15,000 off instantly on the Europe Tour Package. Discount applies at checkout when using eligible credit cards. Valid for a limited period.');
INSERT INTO deals VALUES ('D062', 'P026', 'offer',   185000, 12000, 0, 173000, 'Early bird special — save ₹12,000 on Europe Tour Package. Discount applied automatically at checkout for advance bookings, no code needed. Available while stocks last.');


-- ============================================================
-- CARDS  (8)
-- ============================================================
INSERT INTO cards VALUES ('C001', 'HDFC Millennia');
INSERT INTO cards VALUES ('C002', 'SBI Cashback');
INSERT INTO cards VALUES ('C003', 'ICICI Amazon Pay');
INSERT INTO cards VALUES ('C004', 'Axis Flipkart');
INSERT INTO cards VALUES ('C005', 'HDFC Regalia');
INSERT INTO cards VALUES ('C006', 'Amex Gold');
INSERT INTO cards VALUES ('C007', 'Kotak 811');
INSERT INTO cards VALUES ('C008', 'RBL ShopRite');


-- ============================================================
-- REWARD RULES  (8 cards × 4 categories = 32 rules)
-- ============================================================
-- Design intent:
--   Every card has a different strength per category.
--   High multiplier + low cap  vs  low multiplier + high cap
--   creates genuine tradeoffs depending on purchase amount.
--
-- ┌─────────────────────┬───────────────┬──────────┬───────────┬───────────┐
-- │ Card                │ electronics   │ fashion  │ groceries │ travel    │
-- ├─────────────────────┼───────────────┼──────────┼───────────┼───────────┤
-- │ HDFC Millennia      │ 5 %, cap 1000 │ 2 %, 500 │ 1 %, 300  │ 3 %, 750  │
-- │ SBI Cashback        │ 3 %, 2500     │ 1 %, 200 │ 5 %, 100  │ 3 %, 1500 │
-- │ ICICI Amazon Pay    │ 2 %, 500      │ 5 %, 100 │ 3 %, 1000 │ 1 %, 300  │
-- │ Axis Flipkart       │ 4 %, 750      │ 3 %, 1500│ 2 %, 500  │ 1 %, 200  │
-- │ HDFC Regalia        │ 1 %, 300      │ 2 %, 1000│ 4 %, 200  │ 5 %, 1000 │
-- │ Amex Gold           │ 2 %, 2000     │ 4 %, 750 │ 1 %, 150  │ 4 %, 2000 │
-- │ Kotak 811           │ 3 %, 500      │ 1 %, 300 │ 2 %, 750  │ 2 %, 1200 │
-- │ RBL ShopRite        │ 1 %, 150      │ 3 %, 2000│ 5 %, 500  │ 2 %, 750  │
-- └─────────────────────┴───────────────┴──────────┴───────────┴───────────┘

-- HDFC Millennia  (strong electronics %, low cap)
INSERT INTO reward_rules VALUES ('R001', 'C001', 'electronics', 0.05, 1000);
INSERT INTO reward_rules VALUES ('R002', 'C001', 'fashion',     0.02,  500);
INSERT INTO reward_rules VALUES ('R003', 'C001', 'groceries',   0.01,  300);
INSERT INTO reward_rules VALUES ('R004', 'C001', 'travel',      0.03,  750);

-- SBI Cashback  (high electronics cap; groceries 5 % but cap ₹100)
INSERT INTO reward_rules VALUES ('R005', 'C002', 'electronics', 0.03, 2500);
INSERT INTO reward_rules VALUES ('R006', 'C002', 'fashion',     0.01,  200);
INSERT INTO reward_rules VALUES ('R007', 'C002', 'groceries',   0.05,  100);
INSERT INTO reward_rules VALUES ('R008', 'C002', 'travel',      0.03, 1500);

-- ICICI Amazon Pay  (fashion 5 % but cap ₹100; groceries solid)
INSERT INTO reward_rules VALUES ('R009', 'C003', 'electronics', 0.02,  500);
INSERT INTO reward_rules VALUES ('R010', 'C003', 'fashion',     0.05,  100);
INSERT INTO reward_rules VALUES ('R011', 'C003', 'groceries',   0.03, 1000);
INSERT INTO reward_rules VALUES ('R012', 'C003', 'travel',      0.01,  300);

-- Axis Flipkart  (balanced; strong fashion cap)
INSERT INTO reward_rules VALUES ('R013', 'C004', 'electronics', 0.04,  750);
INSERT INTO reward_rules VALUES ('R014', 'C004', 'fashion',     0.03, 1500);
INSERT INTO reward_rules VALUES ('R015', 'C004', 'groceries',   0.02,  500);
INSERT INTO reward_rules VALUES ('R016', 'C004', 'travel',      0.01,  200);

-- HDFC Regalia  (high travel %, low cap — wins cheap travel only)
INSERT INTO reward_rules VALUES ('R017', 'C005', 'electronics', 0.01,  300);
INSERT INTO reward_rules VALUES ('R018', 'C005', 'fashion',     0.02, 1000);
INSERT INTO reward_rules VALUES ('R019', 'C005', 'groceries',   0.04,  200);
INSERT INTO reward_rules VALUES ('R020', 'C005', 'travel',      0.05, 1000);

-- Amex Gold  (balanced travel; solid electronics cap)
INSERT INTO reward_rules VALUES ('R021', 'C006', 'electronics', 0.02, 2000);
INSERT INTO reward_rules VALUES ('R022', 'C006', 'fashion',     0.04,  750);
INSERT INTO reward_rules VALUES ('R023', 'C006', 'groceries',   0.01,  150);
INSERT INTO reward_rules VALUES ('R024', 'C006', 'travel',      0.04, 2000);

-- Kotak 811  (modest travel cap; low caps overall)
INSERT INTO reward_rules VALUES ('R025', 'C007', 'electronics', 0.03,  500);
INSERT INTO reward_rules VALUES ('R026', 'C007', 'fashion',     0.01,  300);
INSERT INTO reward_rules VALUES ('R027', 'C007', 'groceries',   0.02,  750);
INSERT INTO reward_rules VALUES ('R028', 'C007', 'travel',      0.02, 1200);

-- RBL ShopRite  (fashion + groceries specialist)
INSERT INTO reward_rules VALUES ('R029', 'C008', 'electronics', 0.01,  150);
INSERT INTO reward_rules VALUES ('R030', 'C008', 'fashion',     0.03, 2000);
INSERT INTO reward_rules VALUES ('R031', 'C008', 'groceries',   0.05,  500);
INSERT INTO reward_rules VALUES ('R032', 'C008', 'travel',      0.02,  750);
