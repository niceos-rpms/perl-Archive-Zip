Name:           perl-Archive-Zip
Version:        1.68
Release:        1%{?dist}
Summary:        Perl library for accessing Zip archives
Summary(ru):    Работа с ZIP-архивами

# lib/Archive/Zip/Member.pm содержит фрагменты/комментарии на базе Info-ZIP (unzip)
# Остальные файлы — GPL-1.0-or-later OR Artistic-1.0-Perl
License:        (GPL-1.0-or-later OR Artistic-1.0-Perl) AND Info-ZIP
URL:            https://metacpan.org/release/Archive-Zip
Source0:        https://cpan.metacpan.org/authors/id/P/PH/PHRED/Archive-Zip-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76

BuildRequires:  perl(Carp)
BuildRequires:  perl(Compress::Raw::Zlib)
BuildRequires:  perl(Config)
BuildRequires:  perl(Cwd)
BuildRequires:  perl(Encode)
BuildRequires:  perl(Exporter)
BuildRequires:  perl(FileHandle)
BuildRequires:  perl(File::Basename)
BuildRequires:  perl(File::Copy)
BuildRequires:  perl(File::Find)
BuildRequires:  perl(File::Path)
BuildRequires:  perl(File::Spec) >= 0.80
BuildRequires:  perl(File::Spec::Unix)
BuildRequires:  perl(File::Temp)
BuildRequires:  perl(IO::File)
BuildRequires:  perl(IO::Seekable)
BuildRequires:  perl(Test::More) >= 0.88
BuildRequires:  perl(Time::Local)
BuildRequires:  perl(constant)
BuildRequires:  perl(integer)
BuildRequires:  perl(lib)
BuildRequires:  perl(strict)
BuildRequires:  perl(vars)
BuildRequires:  perl(utf8)
BuildRequires:  perl(warnings)

BuildRequires:  unzip
BuildRequires:  zip

Requires:       perl(Exporter)
Requires:       perl(File::Spec) >= 0.80

# RU: Убираем «шумные» автозависимости (когда генератор ставит без версий).
# EN: Filter out noisy auto-generated dependencies (e.g. unversioned ones).
%global __requires_exclude %{?__requires_exclude:%__requires_exclude|}^perl\\(File::Spec\\)$

# RU: Если в тестовом окружении/инкрементальных установках в libexec всплывают «общие» модули.
# EN: If "common" modules appear from libexec in test/incremental environments.
%global __requires_exclude %{__requires_exclude}|^perl\\(common\\)

# RU: Не позволяем автопровайдерам/автореквайрам зацепить «тестовые приватные модули из libexec».
# EN: Prevent auto-provides/auto-requires from picking up private test modules under libexec.
%global __provides_exclude_from %{?__provides_exclude_from:%__provides_exclude_from|}^%{_libexecdir}

%description
The Archive::Zip module allows a Perl program to create, manipulate, read, and
write Zip archive files. Zip archives can be created or read from existing zip
files, and written to files, streams, or strings. Members can be added, removed,
extracted, replaced, rearranged, and enumerated, and their metadata can be
queried or modified.

%description -l ru
Archive::Zip позволяет Perl-программам создавать, читать и изменять ZIP-архивы.
Архивы можно создавать с нуля или читать существующие, а затем записывать их
в файл, поток или строку. Элементы (members) можно добавлять/удалять, извлекать,
заменять, переупорядочивать и перечислять, а также изменять их метаданные.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
License:        GPL-1.0-or-later OR Artistic-1.0-Perl
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl-Test-Harness
Requires:       unzip
Requires:       zip

%description -n %{name}-tests
Tests from %{name}. Execute them with "%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Тесты из %{name}. Запускайте их командой: "%{_libexecdir}/%{name}/test".

%prep
%setup -q -n Archive-Zip-%{version}

# RU: Приводим shebang в примерах к системному perl, чтобы генераторы распознавали Perl-скрипты.
# EN: Normalize shebangs in examples to system perl so generators recognize Perl scripts.
for F in examples/*.pl; do
    %{__perl} -MExtUtils::MakeMaker -e "ExtUtils::MM_Unix->fixin(q{$F})"
done

# RU: Помогаем генераторам распознать Perl-скрипты в тестах.
# EN: Help generators recognize Perl scripts in the test suite.
for F in t/*.t; do
    %{__perl} -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!.*perl\b}{$Config{startperl}}' "$F"
    %{__chmod} 0755 "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1

%make_build

%install
%{__rm} -rf %{buildroot}

%make_install

%perl_process_packlist
%perl_gen_filelist
%{_fixperms} -c %{buildroot}

# RU: Установка тестов/примеров в подпакет tests.
# EN: Install tests/examples into the tests subpackage.
%{__mkdir_p} %{buildroot}%{_libexecdir}/%{name}
%{__cp} -a t examples %{buildroot}%{_libexecdir}/%{name}

# RU: Раннер тестов: копируем тесты во временную writable-директорию и запускаем prove там.
# EN: Test runner: copy tests into a temporary writable directory and run prove there.
cat > %{buildroot}%{_libexecdir}/%{name}/test <<'EOF'
#!/bin/sh
set -e
DIR="$(mktemp -d)"
cleanup() { rm -rf "$DIR"; }
trap cleanup EXIT INT TERM
cd "$DIR"
cp -a %{_libexecdir}/%{name}/* ./
exec prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
EOF
%{__chmod} 0755 %{buildroot}%{_libexecdir}/%{name}/test

%check
# RU: Параллельный HARNESS_OPTIONS (по значению из %{?_smp_mflags}).
# EN: Parallel HARNESS_OPTIONS (derived from %{?_smp_mflags}).
export HARNESS_OPTIONS=j$(%{__perl} -e 'if ($ARGV[0] =~ /.*-j([0-9][0-9]*).*/) {print $1} else {print 1}' -- '%{?_smp_mflags}')
%{__make} test

%files -f %{name}.files
%doc Changes examples/
%{_bindir}/crc32

%files -n %{name}-tests
%{_libexecdir}/%{name}

%changelog
* Fri Jan 16 2026 NiceOS Team <niceos@ncsgp.ru> - 1.68-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
