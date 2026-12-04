from PIL import Image

from finish_hive_scarred_material import grade_atlas, temper_skin_highlights


def test_hive_grade_separates_dark_olive_cloth_from_skin_and_keeps_alpha():
    original = Image.new("RGBA", (2, 1))
    original.putdata([(72, 59, 39, 130), (169, 122, 91, 255)])
    cloth, skin = list(grade_atlas(original).getdata())

    assert cloth[1] > cloth[0] and cloth[3] == 130
    assert skin[0] > skin[1] > skin[2] and skin[3] == 255


def test_skin_highlights_leave_the_scar_peak_and_cloth_untouched():
    original = Image.new("RGBA", (4, 1))
    cloth, skin, scar, psi = (42, 59, 39, 130), (185, 143, 125, 210), (255, 251, 234, 255), (41, 204, 78, 255)
    original.putdata([cloth, skin, scar, psi])
    graded_cloth, graded_skin, graded_scar, graded_psi = temper_skin_highlights(original).getdata()
    assert (graded_cloth, graded_scar, graded_psi) == (cloth, scar, psi)
    assert all(graded < original for graded, original in zip(graded_skin[:3], skin[:3]))
    assert graded_skin[3] == skin[3]
