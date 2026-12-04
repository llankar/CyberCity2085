from PIL import Image

from finish_hive_scarred_material import grade_atlas


def test_hive_grade_separates_dark_olive_cloth_from_skin_and_keeps_alpha():
    original = Image.new("RGBA", (2, 1))
    original.putdata([(72, 59, 39, 130), (169, 122, 91, 255)])
    cloth, skin = list(grade_atlas(original).getdata())

    assert cloth[1] > cloth[0] and cloth[3] == 130
    assert skin[0] > skin[1] > skin[2] and skin[3] == 255
