from sqlalchemy.orm import Session

from datetime import timedelta

from models import Employee, Shift, LeaveRequest


# ==================================
# FIND SUITABLE REPLACEMENTS
# ==================================

def find_replacements(db: Session, shift: Shift):

    # Find original employee
    original_employee = db.query(Employee).filter(
        Employee.id == shift.employee_id
    ).first()

    if not original_employee:

        return []

    # Find employees in the same department
    employees = db.query(Employee).filter(
        Employee.department == original_employee.department,
        Employee.is_available == True,
        Employee.id != original_employee.id
    ).all()

    suitable_employees = []

    shift_duration = (
        shift.end_time.hour * 60 + shift.end_time.minute
        -
        shift.start_time.hour * 60 - shift.start_time.minute
    ) / 60

    week_start = shift.shift_date - timedelta(days=6)

    for employee in employees:

        # --------------------------------
        # CHECK SKILLS
        # --------------------------------

        skill_score = 0

        if shift.required_skill:

            employee_skills = [
                skill.strip().lower()
                for skill in (employee.skills or "").split(",")
            ]

            if shift.required_skill.lower() not in employee_skills:

                continue

            skill_score = 40

        else:

            skill_score = 40

        # --------------------------------
        # CHECK EXISTING SHIFTS
        # --------------------------------

        existing_shifts = db.query(Shift).filter(
            Shift.employee_id == employee.id,
            Shift.shift_date == shift.shift_date,
            Shift.status != "Cancelled"
        ).all()

        conflict = False

        for existing in existing_shifts:

            if (
                existing.start_time < shift.end_time
                and existing.end_time > shift.start_time
            ):

                conflict = True

                break

        if conflict:

            continue

        # --------------------------------
        # CHECK APPROVED LEAVE
        # --------------------------------

        leave = db.query(LeaveRequest).filter(
            LeaveRequest.employee_id == employee.id,
            LeaveRequest.status == "Approved",
            LeaveRequest.start_date <= shift.shift_date,
            LeaveRequest.end_date >= shift.shift_date
        ).first()

        if leave:

            continue

        # --------------------------------
        # CHECK WEEKLY WORKING HOURS
        # --------------------------------

        weekly_shifts = db.query(Shift).filter(
            Shift.employee_id == employee.id,
            Shift.shift_date >= week_start,
            Shift.shift_date <= shift.shift_date,
            Shift.status != "Cancelled"
        ).all()

        weekly_hours = 0

        for existing in weekly_shifts:

            duration = (
                existing.end_time.hour * 60 + existing.end_time.minute
                -
                existing.start_time.hour * 60 - existing.start_time.minute
            ) / 60

            weekly_hours += duration

        if weekly_hours + shift_duration > 48:

            continue

        # --------------------------------
        # CALCULATE MATCH SCORE
        # --------------------------------

        score = 100

        # Reduce score based on workload
        score -= weekly_hours

        suitable_employees.append({

            "employee_id": employee.id,

            "employee_name": employee.employee_name,

            "department": employee.department,

            "skills": employee.skills,

            "weekly_hours": weekly_hours,

            "match_score": score

        })

    # --------------------------------
    # SORT BEST EMPLOYEE FIRST
    # --------------------------------

    suitable_employees.sort(
        key=lambda employee: employee["match_score"],
        reverse=True
    )

    return suitable_employees