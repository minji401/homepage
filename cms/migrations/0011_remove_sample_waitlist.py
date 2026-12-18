from django.db import migrations

# 예전 버전이 서버를 처음 켤 때 자동으로 넣던 예시 대기자. 이름·구분·순번이 모두 같은 줄만 지운다.
SAMPLE_ROWS = [
    ("김순자", "입소시설", 3),
    ("박영수", "주·야간보호 일반", 1),
    ("이정숙", "입소시설", 7),
    ("최만호", "주·야간 치매전담", 2),
]


def remove_samples(apps, schema_editor):
    WaitlistEntry = apps.get_model("cms", "WaitlistEntry")
    for name, kind, no in SAMPLE_ROWS:
        WaitlistEntry.objects.filter(name=name, service_type=kind, queue_no=no).delete()


class Migration(migrations.Migration):
    dependencies = [("cms", "0010_application_cancel")]
    operations = [migrations.RunPython(remove_samples, migrations.RunPython.noop)]
