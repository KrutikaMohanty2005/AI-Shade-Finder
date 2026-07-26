-- AI Shade Finder Sample Data
USE ai_shade_finder;

-- Sample Products Dataset
INSERT INTO products (name, brand, category, shade_name, shade_code, price, finish, coverage, suitable_skin_tones, suitable_undertones, suitable_skin_types, is_cruelty_free, is_vegan, description) VALUES
-- Foundations
('Fit Me Matte + Poreless Foundation', 'Maybelline', 'Foundation', 'Warm Beige', '220', 8.99, 'Matte', 'Medium', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["Oily", "Combination"]', TRUE, FALSE, 'Natural coverage with a matte finish'),
('Fit Me Matte + Poreless Foundation', 'Maybelline', 'Foundation', 'Classic Ivory', '120', 8.99, 'Matte', 'Medium', '["Fair", "Light"]', '["Cool", "Neutral"]', '["Oily", "Combination"]', TRUE, FALSE, 'Natural coverage with a matte finish'),
('Fit Me Dewy + Smooth Foundation', 'Maybelline', 'Foundation', 'Sun Beige', '310', 8.99, 'Dewy', 'Medium', '["Medium", "Tan"]', '["Warm", "Olive"]', '["Dry", "Normal"]', TRUE, FALSE, 'Hydrating formula with radiant finish'),
('Lumi Magique Foundation', 'L\'Oréal Paris', 'Foundation', 'Rose Beige', 'D2', 14.99, 'Natural', 'Full', '["Light", "Medium"]', '["Cool", "Neutral"]', '["Normal", "Combination"]', TRUE, FALSE, '24-hour wear with luminous finish'),
('True Match Foundation', 'L\'Oréal Paris', 'Foundation', 'Sand Beige', 'D3', 12.99, 'Natural', 'Medium', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Blendable formula with true-to-skin match'),
('Ace of Base Foundation', 'Lakme', 'Foundation', 'Ivory Rose', '01', 9.99, 'Matte', 'Full', '["Fair", "Light"]', '["Cool", "Neutral"]', '["Oily", "Combination"]', TRUE, FALSE, 'Full coverage matte foundation'),
('9 to 5 Primer + Matte Foundation', 'Lakme', 'Foundation', 'Maple Sugar', '03', 11.99, 'Matte', 'Medium', '["Medium", "Tan"]', '["Warm", "Olive"]', '["Oily", "Combination"]', TRUE, FALSE, 'Primer-infused long wear foundation'),
('Revlon ColorStay Foundation', 'Revlon', 'Foundation', 'Medium Beige', '240', 13.99, 'Matte', 'Full', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["Oily", "Combination"]', TRUE, FALSE, '24-hour wear foundation'),
('Colorbar USA Foundation', 'Colorbar', 'Foundation', 'Honey Beige', '003', 18.99, 'Satin', 'Full', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["All"]', TRUE, TRUE, 'Silk serum foundation'),
('Stay Quirky Foundation', 'Swiss Beauty', 'Foundation', 'Nude Beige', '02', 7.99, 'Matte', 'Medium', '["Light", "Medium"]', '["Neutral", "Cool"]', '["Normal", "Combination"]', TRUE, FALSE, 'Lightweight matte foundation'),
('MARS Foundation', 'MARS Cosmetics', 'Foundation', 'Warm Sand', '03', 10.99, 'Satin', 'Full', '["Medium", "Tan"]', '["Warm", "Olive"]', '["All"]', TRUE, TRUE, 'High coverage satin foundation'),
('Fondotinta Foundation', 'Faces Canada', 'Foundation', 'Natural Beige', '02', 12.99, 'Natural', 'Medium', '["Light", "Medium"]', '["Neutral", "Warm"]', '["Normal", "Dry"]', TRUE, TRUE, 'Skin-loving formula'),
('Kay Beauty Foundation', 'Kay Beauty', 'Foundation', 'Toast', '04', 15.99, 'Satin', 'Full', '["Tan", "Deep"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'HD Studio foundation'),
('Huda Beauty Foundation', 'Huda Beauty', 'Foundation', 'Toasted Coconut', '430G', 39.99, 'Matte', 'Full', '["Tan", "Deep"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Faux Filter foundation'),
('MAC Studio Fix Foundation', 'MAC Cosmetics', 'Foundation', 'NC42', 'NC42', 36.00, 'Matte', 'Full', '["Tan", "Deep"]', '["Warm", "Olive"]', '["All"]', TRUE, FALSE, '12-hour wear foundation'),
('Prolongwear Foundation', 'MAC Cosmetics', 'Foundation', 'NC30', 'NC30', 36.00, 'Natural', 'Full', '["Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Long-wearing comfortable foundation'),

-- Concealers
('Fit Me Concealer', 'Maybelline', 'Concealer', 'Sand Sable', '25', 7.99, 'Natural', 'Medium', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Weightless coverage'),
('Fit Me Concealer', 'Maybelline', 'Concealer', 'Fair', '15', 7.99, 'Natural', 'Medium', '["Fair", "Light"]', '["Cool", "Neutral"]', '["All"]', TRUE, FALSE, 'Weightless coverage'),
('Instant Age Rewind Concealer', 'Maybelline', 'Concealer', 'Brightener', '160', 9.99, 'Natural', 'Medium', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Brightening treatment concealer'),
('Lumi Magique Concealer', 'L\'Oréal Paris', 'Concealer', 'Light', '01', 11.99, 'Natural', 'Full', '["Fair", "Light"]', '["Cool", "Neutral"]', '["All"]', TRUE, FALSE, 'Brightening concealer'),
('Ace of Base Concealer', 'Lakme', 'Concealer', 'Ivory', '01', 8.99, 'Matte', 'Full', '["Fair", "Light"]', '["Cool", "Neutral"]', '["Oily", "Combination"]', TRUE, FALSE, 'Full coverage concealer'),
('Colorbar Concealer', 'Colorbar', 'Concealer', 'Honey', '003', 14.99, 'Satin', 'Full', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["All"]', TRUE, TRUE, 'Flawless finish concealer'),
('MARS Concealer', 'MARS Cosmetics', 'Concealer', 'Medium', '02', 9.99, 'Natural', 'Medium', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["All"]', TRUE, TRUE, 'Crease-proof concealer'),
('Kay Beauty Concealer', 'Kay Beauty', 'Concealer', 'Tan', '03', 12.99, 'Satin', 'Full', '["Tan", "Deep"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'HD Studio concealer'),
('Huda Beauty Concealer', 'Huda Beauty', 'Concealer', 'Toffee', '04', 29.99, 'Matte', 'Full', '["Tan", "Deep"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Overachiever concealer'),
('MAC Pro Longwear Concealer', 'MAC Cosmetics', 'Concealer', 'NC30', 'NC30', 28.00, 'Matte', 'Full', '["Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, '12-hour wear concealer'),

-- Blushes
('Fit Me Blush', 'Maybelline', 'Blush', 'Peach', '100', 6.99, 'Matte', 'Light', '["Fair", "Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Natural flush of color'),
('Fit Me Blush', 'Maybelline', 'Blush', 'Rose', '200', 6.99, 'Matte', 'Light', '["Light", "Medium"]', '["Cool", "Neutral"]', '["All"]', TRUE, FALSE, 'Natural flush of color'),
('Lumi Magique Blush', 'L\'Oréal Paris', 'Blush', 'Coral Glow', '01', 11.99, 'Dewy', 'Light', '["Medium", "Tan"]', '["Warm", "Olive"]', '["All"]', TRUE, FALSE, 'Luminous cheek color'),
('Lakme Blush', 'Lakme', 'Blush', 'Rose Pink', '02', 7.99, 'Matte', 'Light', '["Light", "Medium"]', '["Cool", "Neutral"]', '["All"]', TRUE, FALSE, 'Silky smooth blush'),
('Colorbar Blush', 'Colorbar', 'Blush', 'Berry', '005', 12.99, 'Satin', 'Medium', '["Medium", "Tan", "Deep"]', '["Cool", "Neutral"]', '["All"]', TRUE, TRUE, 'Silk blend blush'),
('Swiss Beauty Blush', 'Swiss Beauty', 'Blush', 'Peach', '01', 5.99, 'Matte', 'Light', '["Fair", "Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Baked blush formula'),
('MARS Blush', 'MARS Cosmetics', 'Blush', 'Coral', '03', 8.99, 'Satin', 'Medium', '["Medium", "Tan"]', '["Warm", "Olive"]', '["All"]', TRUE, TRUE, 'High pigment blush'),
('Faces Canada Blush', 'Faces Canada', 'Blush', 'Mauve', '04', 10.99, 'Satin', 'Medium', '["Light", "Medium", "Tan"]', '["Cool", "Neutral"]', '["All"]', TRUE, TRUE, 'Ultra smooth blush'),
('Kay Beauty Blush', 'Kay Beauty', 'Blush', 'Terracotta', '05', 11.99, 'Matte', 'Medium', '["Medium", "Tan", "Deep"]', '["Warm", "Olive"]', '["All"]', TRUE, FALSE, 'HD Studio blush'),
('Huda Beauty Blush', 'Huda Beauty', 'Blush', 'Peachy', '01', 24.99, 'Matte', 'Medium', '["Fair", "Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Powder blush'),
('MAC Blush', 'MAC Cosmetics', 'Blush', 'Peach', 'Peach', 24.00, 'Satin', 'Medium', '["Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Powder blush'),

-- Lipsticks
('Color Sensational Lipstick', 'Maybelline', 'Lipstick', 'Nude Peach', '657', 8.99, 'Matte', 'Full', '["Fair", "Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Comfortable matte lipstick'),
('Color Sensational Lipstick', 'Maybelline', 'Lipstick', 'Warm Brown', '660', 8.99, 'Matte', 'Full', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Comfortable matte lipstick'),
('Color Sensational Lipstick', 'Maybelline', 'Lipstick', 'Classic Red', '645', 8.99, 'Matte', 'Full', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Comfortable matte lipstick'),
('L\'Oréal Paris Lipstick', 'L\'Oréal Paris', 'Lipstick', 'Rose Nude', '233', 10.99, 'Satin', 'Full', '["Light", "Medium"]', '["Cool", "Neutral"]', '["All"]', TRUE, FALSE, 'Color Riche lipstick'),
('L\'Oréal Paris Lipstick', 'L\'Oréal Paris', 'Lipstick', 'Warm Spice', '248', 10.99, 'Satin', 'Full', '["Medium", "Tan"]', '["Warm", "Olive"]', '["All"]', TRUE, FALSE, 'Color Riche lipstick'),
('Lakme Lipstick', 'Lakme', 'Lipstick', 'Berry Crush', '03', 6.99, 'Matte', 'Full', '["Light", "Medium", "Tan"]', '["Cool", "Neutral"]', '["All"]', TRUE, FALSE, '9 to 5 primer matte'),
('Lakme Lipstick', 'Lakme', 'Lipstick', 'Coral Blush', '01', 6.99, 'Matte', 'Full', '["Fair", "Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, '9 to 5 primer matte'),
('Colorbar Lipstick', 'Colorbar', 'Lipstick', 'Nude Mauve', '001', 14.99, 'Matte', 'Full', '["Light", "Medium"]', '["Cool", "Neutral"]', '["All"]', TRUE, TRUE, 'Matte lick lipstick'),
('Colorbar Lipstick', 'Colorbar', 'Lipstick', 'Hot Scarlet', '008', 14.99, 'Matte', 'Full', '["All"]', '["All"]', '["All"]', TRUE, TRUE, 'Matte lick lipstick'),
('Swiss Beauty Lipstick', 'Swiss Beauty', 'Lipstick', 'Nude Peach', '01', 4.99, 'Matte', 'Full', '["Fair", "Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Bold matte lipstick'),
('MARS Lipstick', 'MARS Cosmetics', 'Lipstick', 'Warm Brown', '05', 7.99, 'Matte', 'Full', '["Medium", "Tan"]', '["Warm", "Neutral"]', '["All"]', TRUE, TRUE, 'Lip Affair matte'),
('Faces Canada Lipstick', 'Faces Canada', 'Lipstick', 'Rose Pink', '03', 9.99, 'Satin', 'Full', '["Light", "Medium"]', '["Cool", "Neutral"]', '["All"]', TRUE, TRUE, 'Ultimate pro matte'),
('Kay Beauty Lipstick', 'Kay Beauty', 'Lipstick', 'Classic Red', '06', 12.99, 'Matte', 'Full', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Matteinee matte lipstick'),
('Huda Beauty Lipstick', 'Huda Beauty', 'Lipstick', 'Bombshell', '001', 25.99, 'Matte', 'Full', '["Fair", "Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Power Bullet matte'),
('Huda Beauty Lipstick', 'Huda Beauty', 'Lipstick', 'Icon', '003', 25.99, 'Matte', 'Full', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Power Bullet matte'),
('MAC Lipstick', 'MAC Cosmetics', 'Lipstick', 'Velvet Teddy', 'Velvet Teddy', 20.00, 'Matte', 'Full', '["Light", "Medium"]', '["Warm", "Neutral"]', '["All"]', TRUE, FALSE, 'Iconic matte lipstick'),
('MAC Lipstick', 'MAC Cosmetics', 'Lipstick', 'Ruby Woo', 'Ruby Woo', 20.00, 'Matte', 'Full', '["All"]', '["Cool"]', '["All"]', TRUE, FALSE, 'Retro matte lipstick'),
('MAC Lipstick', 'MAC Cosmetics', 'Lipstick', 'Diva', 'Diva', 20.00, 'Matte', 'Full', '["Tan", "Deep"]', '["Cool", "Neutral"]', '["All"]', TRUE, FALSE, 'Intense dark red'),

-- Primers
('Fit Me Matte + Poreless Primer', 'Maybelline', 'Primer', 'Universal', '01', 9.99, 'Matte', 'Light', '["All"]', '["All"]', '["Oily", "Combination"]', TRUE, FALSE, 'Mattifying primer'),
('Lumi Magique Primer', 'L\'Oréal Paris', 'Primer', 'Glow', '01', 12.99, 'Dewy', 'Light', '["All"]', '["All"]', '["Dry", "Normal"]', TRUE, FALSE, 'Illuminating primer'),
('Lakme Blur Perfect Primer', 'Lakme', 'Primer', 'Universal', '01', 8.99, 'Matte', 'Light', '["All"]', '["All"]', '["Oily", "Combination"]', TRUE, FALSE, 'Pore minimizing primer'),
('Colorbar Primer', 'Colorbar', 'Primer', 'Perfect Match', '001', 16.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, TRUE, 'Silk blend primer'),
('MARS Primer', 'MARS Cosmetics', 'Primer', 'Mattifying', '01', 8.99, 'Matte', 'Light', '["All"]', '["All"]', '["Oily", "Combination"]', TRUE, TRUE, 'Oil-free primer'),
('Faces Canada Primer', 'Faces Canada', 'Primer', 'Hydrating', '02', 11.99, 'Dewy', 'Light', '["All"]', '["All"]', '["Dry", "Normal"]', TRUE, TRUE, 'Skin care primer'),
('Kay Beauty Primer', 'Kay Beauty', 'Primer', 'Glow', '01', 13.99, 'Dewy', 'Light', '["All"]', '["All"]', '["Dry", "Normal"]', TRUE, FALSE, 'Illuminating primer'),

-- Setting Sprays
('Fit Me Setting Spray', 'Maybelline', 'Setting Spray', 'Matte', '01', 9.99, 'Matte', 'Light', '["All"]', '["All"]', '["Oily", "Combination"]', TRUE, FALSE, '12-hour wear setting spray'),
('L\'Oréal Paris Setting Spray', 'L\'Oréal Paris', 'Setting Spray', 'Infallible', '01', 12.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, '24-hour setting spray'),
('Lakme Setting Spray', 'Lakme', 'Setting Spray', 'Absolute', '01', 7.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Oil-free setting spray'),
('Colorbar Setting Spray', 'Colorbar', 'Setting Spray', 'Fixing', '001', 14.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, TRUE, 'Makeup fixer spray'),
('MAC Setting Spray', 'MAC Cosmetics', 'Setting Spray', 'Fix+', 'Original', 26.00, 'Dewy', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Hydrating mist'),

-- Moisturizers
('Hydra Extreme Moisturizer', 'Maybelline', 'Moisturizer', 'Normal', '01', 11.99, 'Natural', 'Light', '["All"]', '["All"]', '["Normal", "Combination"]', TRUE, FALSE, '24-hour hydration'),
('L\'Oréal Paris Moisturizer', 'L\'Oréal Paris', 'Moisturizer', 'Revitalift', '01', 19.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Anti-aging moisturizer'),
('Lakme Moisturizer', 'Lakme', 'Moisturizer', 'Peach Milk', '01', 6.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Light moisturizer'),
('Colorbar Moisturizer', 'Colorbar', 'Moisturizer', 'Hydrating', '001', 15.99, 'Natural', 'Light', '["All"]', '["All"]', '["Dry", "Normal"]', TRUE, TRUE, 'Nourishing moisturizer'),
('Huda Beauty Moisturizer', 'Huda Beauty', 'Moisturizer', 'Glass', '01', 32.99, 'Dewy', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'Glass skin moisturizer'),

-- Sunscreens
('UV Protect Sunscreen', 'Maybelline', 'Sunscreen', 'SPF 50', '01', 12.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'UV protection'),
('L\'Oréal Paris Sunscreen', 'L\'Oréal Paris', 'Sunscreen', 'UV Perfect', '01', 16.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'UV protection'),
('Lakme Sunscreen', 'Lakme', 'Sunscreen', 'Sun Expert', '01', 8.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, FALSE, 'SPF 50 protection'),
('Colorbar Sunscreen', 'Colorbar', 'Sunscreen', 'UV Shield', '001', 18.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, TRUE, 'Broad spectrum protection'),
('Faces Canada Sunscreen', 'Faces Canada', 'Sunscreen', 'SPF 50', '01', 10.99, 'Natural', 'Light', '["All"]', '["All"]', '["All"]', TRUE, TRUE, 'Lightweight sunscreen');
