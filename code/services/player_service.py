import re
from repositories.player_repository import (
    update_player_profile,
    update_player_roster
)


def normalize_optional_text(value):

    if value is None:
        return None

    value = str(value).strip()

    return value if value else None


def save_player_profile(
    player_id,
    full_name,
    preferred_position,
    nationality
):

    full_name = normalize_optional_text(full_name)

    if not full_name:
        raise ValueError("Player name is required.")

    preferred_position = normalize_optional_text(
        preferred_position
    )

    nationality = normalize_optional_text(
        nationality
    )

    if len(full_name) > 200:
        raise ValueError("Player name is too long.")

    if preferred_position and len(preferred_position) > 60:
        raise ValueError("Position is too long.")

    if nationality and len(nationality) > 100:
        raise ValueError("Nationality is too long.")

    updated_player = update_player_profile(
        player_id=player_id,
        full_name=full_name,
        preferred_position=preferred_position,
        nationality=nationality
    )

    if updated_player is None:
        raise ValueError("Player not found.")

    return updated_player


def validate_text(value, field_name, max_length):

    value = normalize_optional_text(value)

    if value and len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return value


def save_player_roster(
    team_id,
    season_id,
    player_id,
    jersey_number,
    position,
    height_inches,
    academic_year,
    hometown,
    high_school,
    previous_school
):

    # Jersey number validation
    jersey_number = normalize_optional_text(jersey_number)

    if jersey_number is not None:
        if not re.fullmatch(r"[0-9]{1,2}", jersey_number):
            raise ValueError(
                "Jersey number must contain one or two digits."
            )

    # Height validation
    if height_inches is not None:

        height = normalize_optional_text(height_inches)

        if height is None:
            height_inches = None

        elif not re.fullmatch(r"[0-9]+", height):
            raise ValueError(
                "Height must be a positive integer."
            )

        else:
            height_inches = int(height)

            if height_inches <= 0:
                raise ValueError(
                    "Height must be greater than zero."
                )

    # Text field validation
    position = validate_text(position, "Position", 60)

    academic_year = validate_text(
        academic_year, "Academic year", 30
    )

    hometown = validate_text(hometown, "Hometown", 150)

    high_school = validate_text(
        high_school, "High school", 200
    )

    previous_school = validate_text(
        previous_school, "Previous school", 200
    )

    # Update roster record
    updated_roster = update_player_roster(
        team_id=team_id,
        season_id=season_id,
        player_id=player_id,
        jersey_number=jersey_number,
        position=position,
        height_inches=height_inches,
        academic_year=academic_year,
        hometown=hometown,
        high_school=high_school,
        previous_school=previous_school
    )

    if updated_roster is None:
        raise ValueError("Roster record not found.")

    return updated_roster


if __name__ == "__main__":

    try:
        save_player_roster(
            team_id=46,
            season_id=5,
            player_id=91,
            jersey_number="-16",
            position="Defender",
            height_inches=68,
            academic_year="Senior",
            hometown="Ontario, Calif.",
            high_school="Eleanor Roosevelt HS",
            previous_school=None
        )

    except ValueError as error:
        print("Validation successful:", error)